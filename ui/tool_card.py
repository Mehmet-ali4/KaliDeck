"""Yeniden kullanılabilir keşif aracı kartı bileşeni (ToolCard) ve FlagChip."""

from __future__ import annotations

import shlex
from typing import Any

from PyQt6.QtCore import QEvent, QObject, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QEnterEvent, QFont, QResizeEvent
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.tools_config import (
    CATEGORY_ALL,
    PREVIEW_TARGET,
    TARGET_FILE,
    TARGET_NONE,
    build_args,
    build_command,
    example_command,
    parse_extra,
    sanitize_target,
    validate_target,
)
from ui.flow_layout import FlowWidget
from ui.styles import ensure_dark_tooltip_palette

DEFAULT_FLAG_INFO = "Açıklamasını görmek için bir parametrenin üzerine gelin veya tıklayın."


class FlagChip(QWidget):
    """Tek bir tıklanabilir parametre (flag) düğmesi ve isteğe bağlı değer kutusu."""

    changed = pyqtSignal()
    hovered = pyqtSignal(bool)
    toggled_state = pyqtSignal(bool)

    def __init__(self, flag_def: dict[str, Any], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.flag_def = flag_def
        self.group: str | None = flag_def.get("group")
        self.value_input: QLineEdit | None = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(3)

        flag_name = str(flag_def["flag"])
        label = str(flag_def.get("label", flag_name))
        desc = str(flag_def.get("desc", ""))
        tooltip = self.description_text()

        self.button = QPushButton(label)
        self.button.setObjectName("FlagChip")
        self.button.setCheckable(True)
        self.button.setChecked(bool(flag_def.get("default", False)))
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.setToolTip(tooltip)
        self.button.toggled.connect(self._on_toggled)
        layout.addWidget(self.button)

        if flag_def.get("needs_value"):
            default_val = str(flag_def.get("value", ""))
            val_placeholder = str(flag_def.get("placeholder", ""))
            self.value_input = QLineEdit(default_val)
            self.value_input.setObjectName("FlagValue")
            if val_placeholder:
                self.value_input.setPlaceholderText(val_placeholder)
            tip_val = default_val or (f"<{val_placeholder}>" if val_placeholder else "")
            self.value_input.setToolTip(f"{desc}\nDeğer: {tip_val}" if desc and tip_val else (desc or tip_val))
            self.value_input.setEnabled(self.button.isChecked())
            self.value_input.setCursorPosition(0)
            sample_val = default_val or val_placeholder
            mono_w = self.value_input.fontMetrics().horizontalAdvance(sample_val)
            self.value_input.setFixedWidth(max(52, min(175, mono_w + 26)))
            self.value_input.textChanged.connect(lambda _t: self.changed.emit())
            self.value_input.installEventFilter(self)
            layout.addWidget(self.value_input)

        self.button.installEventFilter(self)

    def description_text(self) -> str:
        """Kart içi bilgi satırı ve tooltip için '<flag>: <açıklama>' metnini döndürür."""
        flag_name = str(self.flag_def["flag"])
        desc = str(self.flag_def.get("desc", "")).strip()
        return f"{flag_name}: {desc}" if desc else flag_name

    def enterEvent(self, event: QEnterEvent | None) -> None:  # noqa: N802
        super().enterEvent(event)
        self.hovered.emit(True)

    def leaveEvent(self, event: QEvent | None) -> None:  # noqa: N802
        super().leaveEvent(event)
        self.hovered.emit(False)

    def eventFilter(self, watched: QObject | None, event: QEvent | None) -> bool:  # noqa: N802
        if event is not None and watched in (self.button, self.value_input):
            etype = event.type()
            if etype == QEvent.Type.Enter:
                self.hovered.emit(True)
            elif etype == QEvent.Type.Leave and not self.underMouse():
                self.hovered.emit(False)
        return super().eventFilter(watched, event)

    def _on_toggled(self, checked: bool) -> None:
        if self.value_input is not None:
            self.value_input.setEnabled(checked)
        self.toggled_state.emit(checked)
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


class ToolHelpDialog(QDialog):
    """Aracın Türkçe özetini, tüm parametre tablosunu ve örnek komutunu gösteren koyu rehber."""

    def __init__(self, tool: dict[str, Any], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.tool = tool
        ensure_dark_tooltip_palette()

        self.setObjectName("ParamGuideDialog")
        self.setModal(True)
        self.setWindowTitle(f"{tool['name']} — Parametre Rehberi")
        self.setMinimumSize(560, 400)
        self.resize(680, 540)

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        # Üst özet kartı: ad, kategori ve kısa Türkçe özet
        header_card = QFrame(self)
        header_card.setObjectName("GuideHeaderCard")
        header_layout = QVBoxLayout(header_card)
        header_layout.setContentsMargins(14, 12, 14, 12)
        header_layout.setSpacing(6)

        title_row = QHBoxLayout()
        title_row.setSpacing(10)

        self.title_label = QLabel(str(self.tool["name"]), header_card)
        self.title_label.setObjectName("GuideTitle")

        self.category_label = QLabel(str(self.tool.get("category", "")), header_card)
        self.category_label.setObjectName("GuideCategory")
        self.category_label.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed,
        )

        title_row.addWidget(self.title_label)
        title_row.addStretch(1)

        self.root_badge: QLabel | None = None
        if self.tool.get("requires_root"):
            self.root_badge = QLabel("pkexec • Root", header_card)
            self.root_badge.setObjectName("GuideRootBadge")
            self.root_badge.setSizePolicy(
                QSizePolicy.Policy.Fixed,
                QSizePolicy.Policy.Fixed,
            )
            title_row.addWidget(self.root_badge)

        title_row.addWidget(self.category_label)

        summary_text = str(self.tool.get("summary") or self.tool.get("description", ""))
        self.summary_label = QLabel(summary_text, header_card)
        self.summary_label.setObjectName("GuideSummary")
        self.summary_label.setWordWrap(True)

        header_layout.addLayout(title_row)
        header_layout.addWidget(self.summary_label)
        layout.addWidget(header_card)

        self.note_label: QLabel | None = None
        note_text = str(self.tool.get("note", "")).strip()
        if note_text:
            self.note_label = QLabel(f"Not: {note_text}", self)
            self.note_label.setObjectName("GuideNote")
            self.note_label.setWordWrap(True)
            layout.addWidget(self.note_label)

        # Parametre tablosu
        params_caption = QLabel("Parametreler", self)
        params_caption.setObjectName("GuideSectionLabel")
        layout.addWidget(params_caption)

        flags = list(self.tool.get("flags", []))
        self.params_table = QTableWidget(max(1, len(flags)), 2, self)
        self.params_table.setObjectName("ParamGuideTable")
        self.params_table.setHorizontalHeaderLabels(["Parametre", "Ne İşe Yarar?"])
        self.params_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.params_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.params_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.params_table.setAlternatingRowColors(True)
        self.params_table.setWordWrap(True)
        self.params_table.setShowGrid(True)

        v_header = self.params_table.verticalHeader()
        if v_header is not None:
            v_header.setVisible(False)
            v_header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)

        h_header = self.params_table.horizontalHeader()
        if h_header is not None:
            h_header.setObjectName("ParamGuideHeader")
            h_style = h_header.style()
            if h_style is not None:
                h_style.unpolish(h_header)
                h_style.polish(h_header)
            h_header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            h_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            h_header.setDefaultAlignment(
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
            )

        mono_font = QFont("DejaVu Sans Mono", 10)
        mono_font.setStyleHint(QFont.StyleHint.Monospace)
        mono_font.setBold(True)
        param_color = QColor("#7ee787")

        if flags:
            for row, flag_def in enumerate(flags):
                flag_name = str(flag_def["flag"])
                val_token = f"<{flag_def['placeholder']}>" if flag_def.get("placeholder") else "<değer>"
                if flag_def.get("value_after_target"):
                    param_text = f"{flag_name} <wordlist>"
                elif flag_def.get("needs_value"):
                    sep = str(flag_def.get("sep", " "))
                    param_text = f"{flag_name}={val_token}" if sep == "=" else f"{flag_name} {val_token}"
                else:
                    param_text = flag_name

                desc = str(flag_def.get("desc", "")).strip()
                extras: list[str] = []
                if flag_def.get("needs_value") and flag_def.get("value"):
                    extras.append(f"Varsayılan değer: {flag_def['value']}")
                if flag_def.get("default"):
                    extras.append("Varsayılan seçili")

                if extras:
                    desc_text = f"{desc} ({', '.join(extras)})" if desc else f"({', '.join(extras)})"
                else:
                    desc_text = desc or "Açıklama belirtilmemiş."

                param_item = QTableWidgetItem(param_text)
                param_item.setFont(mono_font)
                param_item.setForeground(param_color)
                param_item.setTextAlignment(
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                )

                desc_item = QTableWidgetItem(desc_text)
                desc_item.setTextAlignment(
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                )

                self.params_table.setItem(row, 0, param_item)
                self.params_table.setItem(row, 1, desc_item)
        else:
            empty_param = QTableWidgetItem("—")
            empty_param.setForeground(QColor("#8b949e"))
            empty_desc = QTableWidgetItem("Bu araç için tanımlı önayar parametresi bulunmuyor.")
            empty_desc.setForeground(QColor("#8b949e"))
            self.params_table.setItem(0, 0, empty_param)
            self.params_table.setItem(0, 1, empty_desc)

        self.params_table.resizeRowsToContents()
        layout.addWidget(self.params_table, 1)

        # Örnek komut bölümü
        example_caption = QLabel("Örnek Komut", self)
        example_caption.setObjectName("GuideSectionLabel")
        layout.addWidget(example_caption)

        self.example_label = QLabel(example_command(self.tool), self)
        self.example_label.setObjectName("GuideExampleCommand")
        self.example_label.setWordWrap(True)
        self.example_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        layout.addWidget(self.example_label)

        # Alt kapatma butonu
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        self.close_btn = QPushButton("Kapat", self)
        self.close_btn.setObjectName("GuideCloseButton")
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_btn.clicked.connect(self.accept)
        btn_row.addWidget(self.close_btn)
        layout.addLayout(btn_row)


class ToolCard(QFrame):
    """Tek bir keşif aracını temsil eden kategori rozetli ve flag destekli kart bileşeni."""

    start_requested = pyqtSignal(dict, list, str)
    validation_failed = pyqtSignal(str)
    preview_changed = pyqtSignal(str)

    def __init__(self, tool: dict[str, Any], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        ensure_dark_tooltip_palette()
        self.tool = tool
        self._full_title = str(tool["name"])
        self._full_description = str(tool.get("description", ""))
        self.flag_chips: list[FlagChip] = []
        self.browse_btn: QPushButton | None = None
        self._hovered_chip: FlagChip | None = None
        self._selected_history: list[FlagChip] = []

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
        header_row.setSpacing(6)

        self.title_label = QLabel(self._full_title)
        self.title_label.setObjectName("CardTitle")
        self.title_label.setWordWrap(False)
        self.title_label.setToolTip(self._full_title)
        self.title_label.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred,
        )

        self.category_badge = QLabel(str(self.tool.get("category", "")))
        self.category_badge.setObjectName("CardCategory")
        self.category_badge.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed,
        )

        self.help_btn = QPushButton("?")
        self.help_btn.setObjectName("HelpButton")
        self.help_btn.setFixedSize(22, 22)
        self.help_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.help_btn.setToolTip(f"{self.tool['name']} parametre rehberi")
        self.help_btn.clicked.connect(self._open_help_dialog)

        header_row.addWidget(self.title_label, 1)
        header_row.addWidget(self.category_badge)
        header_row.addWidget(self.help_btn)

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

        target_type = str(self.tool.get("target_type", ""))
        self.target_input = QLineEdit()
        self.target_input.setObjectName("TargetInput")
        self.target_input.setProperty("error", "false")
        if target_type == TARGET_NONE:
            self.target_input.setPlaceholderText(
                str(self.tool.get("placeholder", "Hedef gerektirmez — doğrudan Başlat'a tıklayın"))
            )
            self.target_input.setReadOnly(True)
            self.target_input.setEnabled(False)
            self.target_input.setClearButtonEnabled(False)
        else:
            self.target_input.setPlaceholderText(str(self.tool.get("placeholder", "example.com")))
            self.target_input.setClearButtonEnabled(True)
            self.target_input.textChanged.connect(self._on_target_changed)
            self.target_input.returnPressed.connect(self._on_start_clicked)
        target_row.addWidget(self.target_input, 1)

        if target_type == TARGET_FILE:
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
                chip.hovered.connect(lambda entered, ch=chip: self._on_chip_hovered(ch, entered))
                chip.toggled_state.connect(
                    lambda checked, ch=chip: self._on_chip_toggled(ch, checked)
                )
                self.flags_container.add_widget(chip)
                self.flag_chips.append(chip)
            self.flags_container.relayout()
            layout.addWidget(self.flags_container)
        else:
            self.flags_container = None

        self._selected_history = [chip for chip in self.flag_chips if chip.is_checked()]

        # Canlı parametre açıklama satırı
        self.flag_info_label = QLabel(DEFAULT_FLAG_INFO)
        self.flag_info_label.setObjectName("FlagInfoLabel")
        self.flag_info_label.setWordWrap(True)
        self.flag_info_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.flag_info_label.setProperty("active", "false")
        self.flag_info_label.setToolTip(DEFAULT_FLAG_INFO)
        min_info_h = max(36, self.flag_info_label.fontMetrics().lineSpacing() * 2 + 10)
        self.flag_info_label.setMinimumHeight(min_info_h)
        layout.addWidget(self.flag_info_label)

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

    def _set_flag_info(self, text: str, active: bool) -> None:
        self.flag_info_label.setText(text)
        self.flag_info_label.setToolTip(text)
        value = "true" if active else "false"
        if self.flag_info_label.property("active") != value:
            self.flag_info_label.setProperty("active", value)
            style = self.flag_info_label.style()
            if style is not None:
                style.unpolish(self.flag_info_label)
                style.polish(self.flag_info_label)
            self.flag_info_label.update()

    def _on_chip_hovered(self, chip: FlagChip, entered: bool) -> None:
        if entered:
            self._hovered_chip = chip
            self._set_flag_info(chip.description_text(), active=True)
            return

        if self._hovered_chip is chip:
            self._hovered_chip = None
        if self._hovered_chip is None:
            self._restore_flag_info()

    def _on_chip_toggled(self, chip: FlagChip, checked: bool) -> None:
        if checked:
            if chip.group:
                self._selected_history = [
                    c for c in self._selected_history if c.group != chip.group
                ]
            if chip in self._selected_history:
                self._selected_history.remove(chip)
            self._selected_history.append(chip)
        else:
            self._selected_history = [c for c in self._selected_history if c is not chip]
        self._set_flag_info(chip.description_text(), active=True)

    def _restore_flag_info(self) -> None:
        self._selected_history = [c for c in self._selected_history if c.is_checked()]
        if self._selected_history:
            self._set_flag_info(self._selected_history[-1].description_text(), active=True)
        else:
            self._set_flag_info(DEFAULT_FLAG_INFO, active=False)

    def create_help_dialog(self) -> ToolHelpDialog:
        """Aracın koyu temalı parametre rehberi diyaloğunu oluşturur."""
        return ToolHelpDialog(self.tool, parent=self)

    def _open_help_dialog(self) -> None:
        self.create_help_dialog().exec()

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
        target_type = str(self.tool.get("target_type", ""))
        if target_type == TARGET_NONE:
            target = ""
        else:
            target = self.sanitized_target() or str(self.tool.get("preview_target") or PREVIEW_TARGET)

        selected = [
            (
                flag_def,
                val if (val or not flag_def.get("needs_value")) else f"<{flag_def.get('placeholder') or 'DEĞER'}>",
            )
            for flag_def, val in self.current_selection()
        ]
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

    def _update_elided_title(self) -> None:
        width = max(40, self.title_label.width())
        elided = self.title_label.fontMetrics().elidedText(
            self._full_title,
            Qt.TextElideMode.ElideRight,
            width,
        )
        self.title_label.setText(elided)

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
        self._update_elided_title()
        self._update_elided_description()
        if self.flags_container is not None:
            self.flags_container.relayout()
