"""ReconDeck ana pencere düzeni: canlı terminal alanı ve araç kart ızgarası."""

from __future__ import annotations

import os

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import (
    QCloseEvent,
    QColor,
    QFont,
    QResizeEvent,
    QTextCharFormat,
    QTextCursor,
)
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from core.runner import CommandRunner
from core.tools_config import TOOLS, build_args, build_command
from ui.tool_card import ToolCard

GRID_COLUMNS = 3

OUTPUT_STYLES: dict[str, tuple[str, bool]] = {
    "stdout": ("#d1fae5", False),
    "stderr": ("#f87171", False),
    "command": ("#7ee787", True),
    "info": ("#60a5fa", False),
    "warning": ("#fbbf24", False),
    "success": ("#22c55e", True),
    "error": ("#ef4444", True),
}


class BrailleSpinner(QLabel):
    """Braille karakterleriyle dönen QTimer tabanlı yükleniyor göstergesi."""

    FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Spinner")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedWidth(20)

        self._frame_index = 0
        self._timer = QTimer(self)
        self._timer.setInterval(80)
        self._timer.timeout.connect(self._advance)

        self.setText(self.FRAMES[0])
        self.hide()

    def _advance(self) -> None:
        self._frame_index = (self._frame_index + 1) % len(self.FRAMES)
        self.setText(self.FRAMES[self._frame_index])

    def is_spinning(self) -> bool:
        return self._timer.isActive()

    def start(self) -> None:
        self._frame_index = 0
        self.setText(self.FRAMES[0])
        self.show()
        if not self._timer.isActive():
            self._timer.start()

    def stop(self) -> None:
        self._timer.stop()
        self.hide()


class MainWindow(QMainWindow):
    """ReconDeck ana masaüstü penceresi."""

    def __init__(self) -> None:
        super().__init__()
        self._is_root = hasattr(os, "geteuid") and os.geteuid() == 0
        self.setWindowTitle("ReconDeck [root]" if self._is_root else "ReconDeck")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)

        self._current_command = ""

        self.runner = CommandRunner(self)
        self.runner.started.connect(self.set_running)
        self.runner.output.connect(self._on_output)
        self.runner.finished.connect(self._on_finished)
        self.runner.error.connect(self._on_runner_error)

        self._build_ui()
        self.terminal.clear()
        self.append_output("ReconDeck hazır. Bir araç seçip hedef girin.", "info")
        if self._is_root:
            self.append_output("[i] Root yetkisiyle çalışıyor (pkexec).", "warning")
        self.set_idle()

    def _build_ui(self) -> None:
        central = QWidget()
        central.setObjectName("CentralWidget")
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(16, 16, 16, 16)
        root_layout.setSpacing(10)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setChildrenCollapsible(False)

        splitter.addWidget(self._build_terminal_panel())
        splitter.addWidget(self._build_cards_panel())
        splitter.setSizes([350, 450])

        root_layout.addWidget(splitter)
        self.setCentralWidget(central)

    def _build_terminal_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("TerminalPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 10, 12, 12)
        layout.setSpacing(8)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        cmd_label = QLabel("Komut:")
        cmd_label.setObjectName("TerminalHeaderLabel")

        self.cmd_preview = QLabel("—")
        self.cmd_preview.setObjectName("CommandPreview")
        self.cmd_preview.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.cmd_preview.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred,
        )
        self.cmd_preview.setMinimumWidth(140)

        self.spinner = BrailleSpinner(parent=panel)

        self.status_label = QLabel("Çalışıyor...")
        self.status_label.setObjectName("StatusLabel")
        self.status_label.hide()

        self.clear_btn = QPushButton("Temizle")
        self.clear_btn.setObjectName("ClearButton")
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.clicked.connect(self.clear_output)

        self.kill_btn = QPushButton("Durdur")
        self.kill_btn.setObjectName("KillButton")
        self.kill_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.kill_btn.setEnabled(False)
        self.kill_btn.clicked.connect(self.on_kill)

        toolbar.addWidget(cmd_label)
        toolbar.addWidget(self.cmd_preview, 1)
        toolbar.addSpacing(6)
        toolbar.addWidget(self.spinner)
        toolbar.addWidget(self.status_label)
        toolbar.addSpacing(4)
        toolbar.addWidget(self.clear_btn)
        toolbar.addWidget(self.kill_btn)

        self.terminal = QPlainTextEdit()
        self.terminal.setObjectName("Terminal")
        self.terminal.setReadOnly(True)
        self.terminal.setMaximumBlockCount(5000)

        mono_font = QFont("DejaVu Sans Mono", 10)
        mono_font.setStyleHint(QFont.StyleHint.Monospace)
        mono_font.setFixedPitch(True)
        self.terminal.setFont(mono_font)

        layout.addLayout(toolbar)
        layout.addWidget(self.terminal, 1)
        return panel

    def _build_cards_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(10)

        header_row = QHBoxLayout()
        title = QLabel("Araçlar")
        title.setObjectName("SectionTitle")

        subtitle = QLabel(f"{len(TOOLS)} keşif şablonu")
        subtitle.setObjectName("SectionSubtitle")

        header_row.addWidget(title)
        header_row.addWidget(subtitle)
        header_row.addStretch(1)

        scroll_area = QScrollArea()
        scroll_area.setObjectName("CardsScrollArea")
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        container = QWidget()
        container.setObjectName("CardsContainer")

        self.cards_grid = QGridLayout(container)
        self.cards_grid.setContentsMargins(0, 2, 0, 4)
        self.cards_grid.setSpacing(16)

        for col in range(GRID_COLUMNS):
            self.cards_grid.setColumnStretch(col, 1)

        self.tool_cards: list[ToolCard] = []
        for idx, tool in enumerate(TOOLS):
            row, col = divmod(idx, GRID_COLUMNS)
            card = ToolCard(tool, parent=container)
            card.start_requested.connect(self.on_start_requested)
            card.validation_failed.connect(self._on_validation_failed)
            self.cards_grid.addWidget(card, row, col)
            self.tool_cards.append(card)

        next_row = (len(TOOLS) + GRID_COLUMNS - 1) // GRID_COLUMNS
        self.cards_grid.setRowStretch(next_row, 1)

        scroll_area.setWidget(container)

        layout.addLayout(header_row)
        layout.addWidget(scroll_area, 1)
        return panel

    # --- Arayüz durum yönetimi ---
    def set_running(self, command: str) -> None:
        """Çalışıyor durumuna geçer: önizleme, spinner, Durdur ve kart kilidini açar."""
        self._current_command = command
        self.spinner.start()
        self.status_label.show()
        self.kill_btn.setEnabled(True)
        for card in self.tool_cards:
            card.set_busy(True)
        self._update_command_preview()
        QTimer.singleShot(0, self._update_command_preview)

    def set_idle(self) -> None:
        """Bekleme durumuna döner: spinner'ı gizler, Durdur'u kilitler ve kartları açar."""
        self.spinner.stop()
        self.status_label.hide()
        self.kill_btn.setEnabled(False)
        for card in self.tool_cards:
            card.set_busy(False)
        QTimer.singleShot(0, self._update_command_preview)

    def append_output(self, text: str, kind: str = "stdout") -> None:
        """Renkli çıktı satırını boşlukları koruyarak terminale ekler ve en alta kaydırır."""
        color_hex, is_bold = OUTPUT_STYLES.get(kind, OUTPUT_STYLES["stdout"])
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color_hex))
        if is_bold:
            fmt.setFontWeight(QFont.Weight.Bold)

        doc = self.terminal.document()
        cursor = QTextCursor(doc)
        cursor.movePosition(QTextCursor.MoveOperation.End)
        if not doc.isEmpty():
            cursor.insertBlock()
        cursor.insertText(text, fmt)

        scrollbar = self.terminal.verticalScrollBar()
        if scrollbar is not None:
            scrollbar.setValue(scrollbar.maximum())

    def clear_output(self) -> None:
        """Terminal çıktısını temizler."""
        self.terminal.clear()

    def _update_command_preview(self) -> None:
        if not self._current_command:
            self.cmd_preview.setText("—")
            self.cmd_preview.setToolTip("")
            return
        self.cmd_preview.setToolTip(self._current_command)
        available = max(60, self.cmd_preview.width() - 20)
        elided = self.cmd_preview.fontMetrics().elidedText(
            self._current_command,
            Qt.TextElideMode.ElideMiddle,
            available,
        )
        self.cmd_preview.setText(elided)

    def resizeEvent(self, event: QResizeEvent | None) -> None:
        super().resizeEvent(event)
        self._update_command_preview()

    # --- Doğrulama ve uyarı ---
    def _on_validation_failed(self, message: str) -> None:
        self.append_output(f"[!] {message}", "warning")
        self._show_warning_dialog(message)

    def _show_warning_dialog(self, message: str) -> None:
        QMessageBox.warning(self, "Hedef gerekli", message)

    # --- QProcess sinyal slotları ---
    def on_start_requested(self, tool: dict[str, str], target: str) -> None:
        if self.runner.is_running():
            self.append_output(
                "[!] Zaten çalışan bir komut var. Önce bitmesini bekleyin veya Durdur'a basın.",
                "warning",
            )
            return

        args = build_args(tool, target)
        display = build_command(tool, target)
        self.append_output(f"$ {display}", "command")
        self.runner.start(args, display)

    def _on_output(self, line: str, channel: str) -> None:
        self.append_output(line, "stderr" if channel == "stderr" else "stdout")

    def _on_finished(self, exit_code: int, status: str) -> None:
        if status == "completed":
            self.append_output(
                f"[✓ Tamamlandı] (çıkış kodu: {exit_code})",
                "success",
            )
        elif status == "stopped":
            self.append_output("[✕ Durduruldu]", "error")
        elif status == "crashed":
            self.append_output(
                f"[✕ Süreç beklenmedik şekilde sonlandı] (kod: {exit_code})",
                "error",
            )
        self.set_idle()

    def _on_runner_error(self, message: str) -> None:
        self.append_output(f"[✕ Hata] {message}", "error")

    def on_kill(self) -> None:
        if not self.runner.is_running():
            return
        self.append_output("[i] Durdurma isteği gönderildi...", "info")
        self.kill_btn.setEnabled(False)
        self.runner.stop()

    def closeEvent(self, event: QCloseEvent | None) -> None:
        self.runner.shutdown()
        super().closeEvent(event)
