"""Yeniden kullanılabilir keşif aracı kartı bileşeni (ToolCard)."""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QResizeEvent
from PyQt6.QtWidgets import (
    QFrame,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
)

from core.tools_config import validate_target


class ToolCard(QFrame):
    """Tek bir keşif aracını temsil eden ViewDNS tarzı kart bileşeni."""

    start_requested = pyqtSignal(dict, str)
    validation_failed = pyqtSignal(str)

    def __init__(self, tool: dict[str, str], parent=None) -> None:
        super().__init__(parent)
        self.tool = tool
        self._full_description = tool.get("description", "")

        self.setObjectName("ToolCard")
        self.setMinimumHeight(168)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        self.title_label = QLabel(self.tool["name"])
        self.title_label.setObjectName("CardTitle")
        self.title_label.setWordWrap(False)

        self.desc_label = QLabel(self._full_description)
        self.desc_label.setObjectName("CardDesc")
        self.desc_label.setWordWrap(False)
        self.desc_label.setToolTip(self._full_description)
        self.desc_label.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred,
        )

        self.target_input = QLineEdit()
        self.target_input.setObjectName("TargetInput")
        self.target_input.setPlaceholderText(self.tool.get("placeholder", "example.com"))
        self.target_input.setProperty("error", "false")
        self.target_input.setClearButtonEnabled(True)
        self.target_input.textChanged.connect(self._clear_error_on_edit)
        self.target_input.returnPressed.connect(self._on_start_clicked)

        accent = self.tool.get("accent", "green")
        self.start_btn = QPushButton("Başlat")
        self.start_btn.setObjectName("StartButton")
        self.start_btn.setProperty("accent", accent)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.setToolTip(f"Şablon: {self.tool['command']}")
        self.start_btn.clicked.connect(self._on_start_clicked)

        layout.addWidget(self.title_label)
        layout.addWidget(self.desc_label)
        layout.addSpacing(4)
        layout.addWidget(self.target_input)
        layout.addWidget(self.start_btn)

    def set_busy(self, busy: bool) -> None:
        """Komut çalışırken kartın Başlat butonunu kilitler ve metnini günceller."""
        self.start_btn.setEnabled(not busy)
        self.start_btn.setText("Bekleyin..." if busy else "Başlat")

    def _set_input_error(self, has_error: bool, message: str = "") -> None:
        value = "true" if has_error else "false"
        self.target_input.setToolTip(message if has_error else "")
        if self.target_input.property("error") != value:
            self.target_input.setProperty("error", value)
            style = self.target_input.style()
            if style is not None:
                style.unpolish(self.target_input)
                style.polish(self.target_input)
            self.target_input.update()

    def _clear_error_on_edit(self, text: str) -> None:
        if text.strip() and self.target_input.property("error") == "true":
            self._set_input_error(False)

    def _on_start_clicked(self) -> None:
        if not self.start_btn.isEnabled():
            return

        target = self.target_input.text().strip()
        error_msg = validate_target(target)
        if error_msg is not None:
            self._set_input_error(True, error_msg)
            self.target_input.setFocus()
            self.validation_failed.emit(error_msg)
            return

        self._set_input_error(False)
        self.start_requested.emit(self.tool, target)

    def _update_elided_description(self) -> None:
        width = max(40, self.desc_label.width())
        elided = self.desc_label.fontMetrics().elidedText(
            self._full_description,
            Qt.TextElideMode.ElideRight,
            width,
        )
        self.desc_label.setText(elided)

    def resizeEvent(self, event: QResizeEvent | None) -> None:
        super().resizeEvent(event)
        self._update_elided_description()
