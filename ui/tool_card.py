"""Yeniden kullanılabilir keşif aracı kartı bileşeni (ToolCard) ve FlagChip."""

from __future__ import annotations

import shlex
from typing import Any

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QResizeEvent
from PyQt6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from core.tools_config import (
    CATEGORY_ALL,
    PREVIEW_TARGET,
    TARGET_FILE,
    build_args,
    build_command,
    parse_extra,
    sanitize_target,
    validate_target,
)
from ui.flow_layout import FlowWidget


class FlagChip(QWidget):
    """Tek bir tıklanabilir parametre (flag) düğmesi ve isteğe bağlı değer kutusu."""

    changed = pyqtSignal()

    def __init__(self, flag_def: dict[str, Any], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.flag_def = flag_def
        self.group: str | None = flag_def.get("group")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(3)

        flag_name = str(flag_def["flag"])
        label = str(flag_def.get("label", flag_name))
        desc = str(flag_def.get("desc", ""))
        tooltip = f"{flag_name}: {desc}" if desc else flag_name

        self.button = QPushButton(label)
        self.button.setObjectName("FlagChip")
        self.button.setCheckable(True)
        self.button.setChecked(bool(flag_def.get("default", False)))
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.setToolTip(tooltip)
        self.button.toggled.connect(self._on_toggled)
        layout.addWidget(self.button)

        self.value_input: QLineEdit | None = None
        if flag_def.get("needs_value"):
            default_val = str(flag_def.get("value", ""))
            self.value_input = QLineEdit(default_val)
            self.value_input.setObjectName("FlagValue")
            self.value_input.setToolTip(f"{desc}\nDeğer: {default_val}" if desc else default_val)
            self.value_input.setEnabled(self.button.isChecked())
            self.value_input.setCursorPosition(0)
            mono_w = self.value_input.fontMetrics().horizontalAdvance(default_val)
            self.value_input.setFixedWidth(max(52, min(200, mono_w + 30)))
            self.value_input.textChanged.connect(lambda _t: self.changed.emit())
            layout.addWidget(self.value_input)

    def _on_toggled(self, checked: bool) -> None:
        if self.value_input is not None:
            self.value_input.setEnabled(checked)
        self.changed.emit()

    def is_checked(self) -> bool:
        return self.button.isChecked()

    def set_checked(self, checked: bool) -> None:
        prev = self.button.blockSignals(True)
        try:
            self.button.setChecked(checked)
        finally:
            self.button.blockSignals(prev)
        if self.value_input is not None:
            self.value_input.setEnabled(checked)

    def value(self) -> str:
        if self.value_input is None:
            return ""
        return self.value_input.text().strip()


class ToolCard(QFrame):
    """Tek bir keşif aracını temsil eden kategori rozetli ve flag destekli kart bileşeni."""

    start_requested = pyqtSignal(dict, list, str)
    validation_failed = pyqtSignal(str)
    preview_changed = pyqtSignal(str)

    def __init__(self, tool: dict[str, Any], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.tool = tool
        self._full_description = str(tool.get("description", ""))
        self.flag_chips: list[FlagChip] = []
        self.browse_btn: QPushButton | None = None

        self.setObjectName("ToolCard")
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        # Başlık ve kategori rozeti
        header_row = QHBoxLayout()
        header_row.setSpacing(8)

        self.title_label = QLabel(str(self.tool["name"]))
        self.title_label.setObjectName("CardTitle")
        self.title_label.setWordWrap(False)

        self.category_badge = QLabel(str(self.tool.get("category", "")))
        self.category_badge.setObjectName("CardCategory")
        self.category_badge.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed,
        )

        header_row.addWidget(self.title_label)
        header_row.addStretch(1)
        header_row.addWidget(self.category_badge)

        self.desc_label = QLabel(self._full_description)
        self.desc_label.setObjectName("CardDesc")
        self.desc_label.setWordWrap(False)
        self.desc_label.setToolTip(self._full_description)
        self.desc_label.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred,
        )

        # Hedef giriş kutusu (+ file tipi için Gözat butonu)
        target_row = QHBoxLayout()
        target_row.setSpacing(6)

        self.target_input = QLineEdit()
        self.target_input.setObjectName("TargetInput")
        self.target_input.setPlaceholderText(str(self.tool.get("placeholder", "example.com")))
        self.target_input.setProperty("error", "false")
        self.target_input.setClearButtonEnabled(True)
        self.target_input.textChanged.connect(self._on_target_changed)
        self.target_input.returnPressed.connect(self._on_start_clicked)
        target_row.addWidget(self.target_input, 1)

        if self.tool.get("target_type") == TARGET_FILE:
            self.browse_btn = QPushButton("Gözat...")
            self.browse_btn.setObjectName("BrowseButton")
            self.browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.browse_btn.clicked.connect(self._on_browse_clicked)
            target_row.addWidget(self.browse_btn)

        layout.addLayout(header_row)
        layout.addWidget(self.desc_label)
        layout.addLayout(target_row)

        # Tıklanabilir flag chip'leri
        flags = self.tool.get("flags", [])
        if flags:
            flags_caption = QLabel("Parametreler")
            flags_caption.setObjectName("FlagsCaption")
            layout.addWidget(flags_caption)

            self.flags_container = FlowWidget(self, h_spacing=6, v_spacing=6)
            for flag_def in flags:
                chip = FlagChip(flag_def, parent=self.flags_container)
                chip.changed.connect(lambda ch=chip: self._on_chip_changed(ch))
                self.flags_container.add_widget(chip)
                self.flag_chips.append(chip)
            self.flags_container.relayout()
            layout.addWidget(self.flags_container)
        else:
            self.flags_container = None

        # Ekstra flag kutusu
        self.extra_input = QLineEdit()
        self.extra_input.setObjectName("ExtraInput")
        self.extra_input.setPlaceholderText("Ekstra flag (opsiyonel)")
        self.extra_input.setToolTip("Elle ek parametre yazın (ör. --reason -v)")
        self.extra_input.setClearButtonEnabled(True)
        self.extra_input.textChanged.connect(lambda _t: self._emit_preview())
        self.extra_input.returnPressed.connect(self._on_start_clicked)
        layout.addWidget(self.extra_input)

        layout.addStretch(1)

        accent = str(self.tool.get("accent", "green"))
        self.start_btn = QPushButton("Başlat")
        self.start_btn.setObjectName("StartButton")
        self.start_btn.setProperty("accent", accent)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.setToolTip(f"Şablon: {self.tool['command']}")
        self.start_btn.clicked.connect(self._on_start_clicked)
        layout.addWidget(self.start_btn)

    def _on_browse_clicked(self) -> None:
        file_path, _selected_filter = QFileDialog.getOpenFileName(
            self,
            "Dosya seç",
            "",
            "Tüm dosyalar (*)",
        )
        if file_path:
            self.target_input.setText(file_path)

    def _on_chip_changed(self, chip: FlagChip) -> None:
        if chip.is_checked() and chip.group:
            for other in self.flag_chips:
                if other is not chip and other.group == chip.group and other.is_checked():
                    other.set_checked(False)
        self._emit_preview()

    def _on_target_changed(self, text: str) -> None:
        if text.strip() and self.target_input.property("error") == "true":
            self._set_input_error(False)
        self._emit_preview()

    def current_selection(self) -> list[tuple[dict[str, Any], str]]:
        """Seçili flag tanımlarını ve değerlerini yapılandırma sırasıyla döndürür."""
        return [
            (chip.flag_def, chip.value())
            for chip in self.flag_chips
            if chip.is_checked()
        ]

    def sanitized_target(self) -> str:
        """Hedef kutusundaki metni aracın hedef tipine göre temizleyerek döndürür."""
        return sanitize_target(str(self.tool.get("target_type", "")), self.target_input.text())

    def build_preview(self) -> str:
        """Güncel hedef, seçili flagler ve ekstra alan ile komut önizlemesini üretir."""
        target = self.sanitized_target() or PREVIEW_TARGET
        selected = self.current_selection()
        extra = self.extra_input.text()
        try:
            return build_command(self.tool, target, selected=selected, extra=extra)
        except ValueError:
            base = build_command(self.tool, target, selected=selected, extra="")
            return f"{base}  [ekstra flag hatalı]"

    def _emit_preview(self) -> None:
        self.preview_changed.emit(self.build_preview())

    def set_busy(self, busy: bool) -> None:
        """Komut çalışırken kartın Başlat butonunu kilitler ve metnini günceller."""
        self.start_btn.setEnabled(not busy)
        self.start_btn.setText("Bekleyin..." if busy else "Başlat")

    def matches(self, query: str, category: str) -> bool:
        """Kartın verilen arama metnine ve kategori filtresine uyup uymadığını kontrol eder."""
        if category != CATEGORY_ALL and self.tool.get("category") != category:
            return False

        needle = query.strip().casefold()
        if not needle:
            return True

        parts = [
            str(self.tool.get("name", "")),
            str(self.tool.get("id", "")),
            str(self.tool.get("description", "")),
            str(self.tool.get("category", "")),
        ]
        for flag_def in self.tool.get("flags", []):
            parts.append(str(flag_def.get("flag", "")))
            parts.append(str(flag_def.get("label", "")))
            parts.append(str(flag_def.get("desc", "")))

        haystack = " ".join(parts).casefold()
        return needle in haystack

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

    def _on_start_clicked(self) -> None:
        if not self.start_btn.isEnabled():
            return

        target_type = str(self.tool.get("target_type", ""))
        raw = self.target_input.text()
        target = sanitize_target(target_type, raw)
        error_msg = validate_target(target_type, target)
        if error_msg is not None:
            self._set_input_error(True, error_msg)
            self.target_input.setFocus()
            self.validation_failed.emit(error_msg)
            return

        for chip in self.flag_chips:
            if chip.is_checked() and chip.flag_def.get("needs_value") and not chip.value():
                label = str(chip.flag_def.get("label", chip.flag_def["flag"]))
                if chip.value_input is not None:
                    chip.value_input.setFocus()
                self.validation_failed.emit(f"'{label}' parametresi için bir değer girin.")
                return

        extra = self.extra_input.text()
        try:
            parse_extra(extra)
        except ValueError:
            self.extra_input.setFocus()
            self.validation_failed.emit("Ekstra flag alanında kapanmamış tırnak var.")
            return

        self._set_input_error(False)
        if target != raw:
            self.target_input.setText(target)

        selected = self.current_selection()
        args = build_args(self.tool, target, selected=selected, extra=extra)
        display = shlex.join(args)
        self.start_requested.emit(self.tool, args, display)

    def _update_elided_description(self) -> None:
        width = max(40, self.desc_label.width())
        elided = self.desc_label.fontMetrics().elidedText(
            self._full_description,
            Qt.TextElideMode.ElideRight,
            width,
        )
        self.desc_label.setText(elided)

    def resizeEvent(self, event: QResizeEvent | None) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._update_elided_description()
        if self.flags_container is not None:
            self.flags_container.relayout()
