"""QProcess tabanlı asenkron komut çalıştırma motoru (CommandRunner)."""

from __future__ import annotations

import codecs
import os
import re
import shutil
import sys

from PyQt6.QtCore import QObject, QProcess, QTimer, pyqtSignal

KILL_GRACE_MS = 2000
_ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07]*(?:\x07|\x1b\\)")

PROGRAM_FALLBACKS: dict[str, tuple[str, ...]] = {
    "httpx": ("httpx-toolkit", "httpx"),
    "nxc": ("nxc", "netexec"),
    "hashid": ("hashid", "haiti"),
}


class CommandRunner(QObject):
    """Dış komutları kabuk (shell) kullanmadan asenkron çalıştırır."""

    started = pyqtSignal(str)
    output = pyqtSignal(str, str)  # (line, channel: "stdout" | "stderr")
    finished = pyqtSignal(int, str)  # (exit_code, status: completed|stopped|crashed|failed)
    error = pyqtSignal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._process: QProcess | None = None
        self._program = ""
        self._used_pkexec = False
        self._stop_requested = False
        self._finalized = False

        self._stdout_buffer = ""
        self._stderr_buffer = ""
        self._stdout_decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self._stderr_decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")

        self._kill_timer = QTimer(self)
        self._kill_timer.setSingleShot(True)
        self._kill_timer.setInterval(KILL_GRACE_MS)
        self._kill_timer.timeout.connect(self._force_kill)

    def is_running(self) -> bool:
        """Aktif bir süreç çalışıyorsa True döner."""
        return (
            self._process is not None
            and self._process.state() != QProcess.ProcessState.NotRunning
        )

    def start(
        self,
        args: list[str],
        display: str,
        working_dir: str | None = None,
    ) -> bool:
        """Verilen argüman listesini asenkron olarak başlatır."""
        if self.is_running() or not args:
            return False

        self._stop_requested = False
        self._finalized = False
        self._stdout_buffer = ""
        self._stderr_buffer = ""
        self._stdout_decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self._stderr_decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")

        has_stdbuf = sys.platform.startswith("linux") and bool(shutil.which("stdbuf"))
        if args[0] == "pkexec" and len(args) >= 2:
            self._used_pkexec = True
            self._program = args[1]
            inner = [self._resolve_program(args[1]), *args[2:]]
            if has_stdbuf:
                inner = ["stdbuf", "-oL", "-eL", *inner]
            launch_args = ["pkexec", *inner]
        else:
            self._used_pkexec = False
            self._program = args[0]
            launch_args = [self._resolve_program(args[0]), *args[1:]]
            if has_stdbuf:
                launch_args = ["stdbuf", "-oL", "-eL", *launch_args]

        process = QProcess(self)
        process.setProcessChannelMode(QProcess.ProcessChannelMode.SeparateChannels)
        if working_dir:
            process.setWorkingDirectory(working_dir)
        process.readyReadStandardOutput.connect(self._read_stdout)
        process.readyReadStandardError.connect(self._read_stderr)
        process.finished.connect(self._on_finished)
        process.errorOccurred.connect(self._on_error)

        self._process = process
        self.started.emit(display)
        process.start(launch_args[0], launch_args[1:])
        return not self._finalized

    def stop(self) -> None:
        """Çalışan süreci nazikçe sonlandırır; süre aşımında zorla kapatır."""
        if not self.is_running() or self._process is None:
            return
        self._stop_requested = True
        if self._used_pkexec:
            self._close_process_pipes(self._process)
        self._process.terminate()
        if not self._kill_timer.isActive():
            self._kill_timer.start()

    def shutdown(self, timeout_ms: int = KILL_GRACE_MS) -> None:
        """Pencere kapanırken aktif süreci güvenli biçimde sonlandırır."""
        if not self.is_running() or self._process is None:
            return
        self._kill_timer.stop()
        self._stop_requested = True
        if self._used_pkexec:
            self._close_process_pipes(self._process)
        self._process.terminate()
        if not self._process.waitForFinished(timeout_ms):
            self._process.kill()
            self._process.waitForFinished(1000)

    @staticmethod
    def _close_process_pipes(process: QProcess) -> None:
        """pkexec alt süreçlerinde SIGPIPE ile sonlanma için I/O borularını kapatır."""
        process.closeWriteChannel()
        process.closeReadChannel(QProcess.ProcessChannel.StandardOutput)
        process.closeReadChannel(QProcess.ProcessChannel.StandardError)

    @staticmethod
    def _resolve_program(program: str) -> str:
        """Kali Linux ikili ad çakışmalarında ve /usr/sbin altında uygun dosyayı seçer."""
        search_path: str | None = None
        if sys.platform.startswith("linux"):
            search_path = os.environ.get("PATH", "") + os.pathsep + "/usr/sbin:/sbin:/usr/local/sbin"

        candidates = PROGRAM_FALLBACKS.get(program, (program,))
        for candidate in candidates:
            resolved = shutil.which(candidate, path=search_path)
            if resolved:
                return resolved
        return program

    def _force_kill(self) -> None:
        if self.is_running() and self._process is not None:
            if self._used_pkexec:
                self._close_process_pipes(self._process)
            self._process.kill()

    def _read_stdout(self) -> None:
        if self._process is None:
            return
        data = bytes(self._process.readAllStandardOutput())
        if data:
            self._consume_chunk(data, "stdout")

    def _read_stderr(self) -> None:
        if self._process is None:
            return
        data = bytes(self._process.readAllStandardError())
        if data:
            self._consume_chunk(data, "stderr")

    def _consume_chunk(self, data: bytes, channel: str, final: bool = False) -> None:
        if channel == "stdout":
            text = self._stdout_decoder.decode(data, final=final)
            buf = self._stdout_buffer + text
        else:
            text = self._stderr_decoder.decode(data, final=final)
            buf = self._stderr_buffer + text

        parts = buf.split("\n")
        remainder = parts.pop() if parts else ""

        for raw_line in parts:
            line = self._normalize_line(raw_line)
            self.output.emit(line, channel)

        if final and remainder:
            self.output.emit(self._normalize_line(remainder), channel)
            remainder = ""

        if channel == "stdout":
            self._stdout_buffer = remainder
        else:
            self._stderr_buffer = remainder

    @staticmethod
    def _normalize_line(raw_line: str) -> str:
        line = raw_line.rstrip("\r")
        if "\r" in line:
            line = line.rsplit("\r", 1)[-1]
        return _ANSI_RE.sub("", line)

    def _flush(self) -> None:
        if self._process is not None:
            out_data = bytes(self._process.readAllStandardOutput())
            err_data = bytes(self._process.readAllStandardError())
        else:
            out_data = b""
            err_data = b""

        self._consume_chunk(out_data, "stdout", final=True)
        self._consume_chunk(err_data, "stderr", final=True)

    def _on_finished(
        self,
        exit_code: int,
        exit_status: QProcess.ExitStatus,
    ) -> None:
        self._kill_timer.stop()
        self._flush()

        if self._stop_requested:
            status = "stopped"
        elif exit_status == QProcess.ExitStatus.CrashExit:
            status = "crashed"
        else:
            status = "completed"

        self._finalize(exit_code, status)

    def _on_error(self, process_error: QProcess.ProcessError) -> None:
        # FailedToStart durumunda QProcess 'finished' sinyali göndermez.
        if process_error == QProcess.ProcessError.FailedToStart:
            self._kill_timer.stop()
            self.error.emit(
                f"Komut başlatılamadı: '{self._program}' bulunamadı veya çalıştırılamıyor."
            )
            self._finalize(-1, "failed")

    def _finalize(self, exit_code: int, status: str) -> None:
        if self._finalized:
            return
        self._finalized = True

        proc = self._process
        self._process = None
        self.finished.emit(exit_code, status)

        if proc is not None:
            proc.deleteLater()
