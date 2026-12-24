"""KaliDeck koyu tema (dark mode) QSS stil tanımları."""

from __future__ import annotations

from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QApplication, QToolTip

_tooltip_palette_applied = False


def ensure_dark_tooltip_palette() -> None:
    """XFCE/X11 altında sistem temasından gelen açık tooltip palet sızıntısını engeller."""
    global _tooltip_palette_applied
    if _tooltip_palette_applied or QApplication.instance() is None:
        return

    bg = QColor("#0d1117")
    fg = QColor("#f0f6fc")
    palette = QPalette(QToolTip.palette())
    palette.setColor(QPalette.ColorRole.ToolTipBase, bg)
    palette.setColor(QPalette.ColorRole.Window, bg)
    palette.setColor(QPalette.ColorRole.Base, bg)
    palette.setColor(QPalette.ColorRole.ToolTipText, fg)
    palette.setColor(QPalette.ColorRole.WindowText, fg)
    palette.setColor(QPalette.ColorRole.Text, fg)
    QToolTip.setPalette(palette)
    _tooltip_palette_applied = True


DARK_STYLESHEET = """
QMainWindow, QWidget#CentralWidget {
    background-color: #0f1117;
    color: #e6edf3;
    font-family: "Segoe UI", "Inter", "Noto Sans", sans-serif;
    font-size: 13px;
}

QSplitter::handle {
    background-color: #21262d;
    height: 5px;
    margin: 2px 12px;
    border-radius: 2px;
}

QSplitter::handle:hover {
    background-color: #3b82f6;
}

/* --- Üst Katman: Terminal Paneli --- */
QFrame#TerminalPanel {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
}

QLabel#TerminalHeaderLabel {
    color: #8b949e;
    font-weight: 600;
    font-size: 12px;
}

QLabel#CommandPreview {
    background-color: #0d1117;
    color: #7ee787;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 4px 10px;
    font-family: "DejaVu Sans Mono", "Cascadia Mono", "Consolas", monospace;
    font-size: 12px;
}

QLabel#StatusLabel {
    color: #60a5fa;
    font-weight: 600;
    font-size: 12px;
}

QLabel#Spinner {
    color: #60a5fa;
    font-family: "DejaVu Sans Mono", "Segoe UI Symbol", monospace;
    font-size: 15px;
}

QPlainTextEdit#Terminal {
    background-color: #000000;
    color: #d1fae5;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 8px;
    selection-background-color: #1f6feb;
    selection-color: #ffffff;
}

/* --- Üst Bar Butonları --- */
QPushButton#ClearButton {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 5px 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#ClearButton:hover {
    background-color: #30363d;
    border-color: #484f58;
}

QPushButton#ClearButton:pressed {
    background-color: #161b22;
}

QPushButton#KillButton {
    background-color: #dc2626;
    color: #ffffff;
    border: 1px solid #b91c1c;
    border-radius: 6px;
    padding: 5px 14px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#KillButton:hover {
    background-color: #b91c1c;
}

QPushButton#KillButton:pressed {
    background-color: #991b1b;
}

QPushButton#KillButton:disabled {
    background-color: #2a2f36;
    color: #6e7681;
    border-color: #30363d;
}

/* --- Alt Katman: Araçlar ve Kart Izgarası --- */
QLabel#SectionTitle {
    color: #e6edf3;
    font-size: 15px;
    font-weight: 700;
    padding-left: 2px;
}

QLabel#SectionSubtitle {
    color: #8b949e;
    font-size: 12px;
}

QScrollArea#CardsScrollArea {
    background-color: transparent;
    border: none;
}

QWidget#CardsContainer {
    background-color: transparent;
}

/* --- ToolCard --- */
QFrame#ToolCard {
    background-color: #1c2128;
    border: 1px solid #30363d;
    border-radius: 10px;
}

QFrame#ToolCard:hover {
    border-color: #3b82f6;
    background-color: #20262f;
}

QLabel#CardTitle {
    color: #f0f6fc;
    font-size: 14px;
    font-weight: 700;
}

QLabel#CardDesc {
    color: #8b949e;
    font-size: 12px;
}

QLineEdit#TargetInput {
    background-color: #0d1117;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 12px;
}

QLineEdit#TargetInput:focus {
    border-color: #3b82f6;
}

QLineEdit#TargetInput[error="true"] {
    border: 1px solid #ef4444;
    background-color: #1c1013;
}

QLineEdit#TargetInput:disabled {
    background-color: #12161e;
    color: #6e7681;
    border: 1px dashed #262c36;
}

QPushButton#StartButton {
    border: none;
    border-radius: 6px;
    padding: 7px 14px;
    font-weight: 600;
    font-size: 12px;
    color: #ffffff;
}

QPushButton#StartButton[accent="green"] {
    background-color: #22c55e;
    color: #052e16;
}

QPushButton#StartButton[accent="green"]:hover {
    background-color: #16a34a;
    color: #ffffff;
}

QPushButton#StartButton[accent="green"]:pressed {
    background-color: #15803d;
    color: #ffffff;
}

QPushButton#StartButton[accent="blue"] {
    background-color: #3b82f6;
    color: #ffffff;
}

QPushButton#StartButton[accent="blue"]:hover {
    background-color: #2563eb;
}

QPushButton#StartButton[accent="blue"]:pressed {
    background-color: #1d4ed8;
}

QPushButton#StartButton[accent="green"]:disabled,
QPushButton#StartButton[accent="blue"]:disabled {
    background-color: #2a2f36;
    color: #6e7681;
}

/* --- İnce Koyu Scrollbar --- */
QScrollBar:vertical {
    background: #0d1117;
    width: 10px;
    margin: 2px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background: #30363d;
    min-height: 28px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background: #484f58;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: none;
    height: 0px;
}

QScrollBar:horizontal {
    background: #0d1117;
    height: 10px;
    margin: 2px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background: #30363d;
    min-width: 28px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal:hover {
    background: #484f58;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    background: none;
    width: 0px;
}

QToolTip {
    background-color: #0d1117;
    color: #f0f6fc;
    border: 1px solid #58a6ff;
    padding: 6px 10px;
    border-radius: 4px;
    font-family: "Segoe UI", "Inter", "Noto Sans", sans-serif;
    font-size: 12px;
    opacity: 255;
}

/* --- Marka, Kategori, Arama ve Flag Chip'leri --- */
QLabel#BrandLabel {
    color: #22c55e;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 0.5px;
}

QLabel#CardCategory {
    color: #8b949e;
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 1px 7px;
    font-size: 10px;
}

QLabel#FlagsCaption {
    color: #6e7681;
    font-size: 11px;
    font-weight: 600;
}

QPushButton#FlagChip {
    background-color: #21262d;
    color: #c9d1d9;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 2px 8px;
    font-family: "DejaVu Sans Mono", "Cascadia Mono", "Consolas", monospace;
    font-size: 11px;
}

QPushButton#FlagChip:hover {
    border-color: #484f58;
}

QPushButton#FlagChip:checked {
    background-color: #1d3b6e;
    border-color: #3b82f6;
    color: #dbeafe;
}

QPushButton#FlagChip:disabled {
    color: #6e7681;
    border-color: #2a2f36;
}

QLineEdit#FlagValue {
    background-color: #0d1117;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 1px 5px;
    font-family: "DejaVu Sans Mono", "Cascadia Mono", "Consolas", monospace;
    font-size: 11px;
}

QLineEdit#FlagValue:focus {
    border-color: #3b82f6;
}

QLineEdit#FlagValue:disabled {
    color: #6e7681;
    background-color: #141820;
}

QLineEdit#ExtraInput {
    background-color: #0d1117;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 11px;
}

QLineEdit#ExtraInput:focus {
    border-color: #3b82f6;
}

QPushButton#BrowseButton {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 6px 10px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#BrowseButton:hover {
    background-color: #30363d;
    border-color: #484f58;
}

QPushButton#BrowseButton:pressed {
    background-color: #161b22;
}

QLineEdit#SearchInput {
    background-color: #0d1117;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}

QLineEdit#SearchInput:focus {
    border-color: #3b82f6;
}

QPushButton#CategoryButton {
    background-color: #161b22;
    color: #c9d1d9;
    border: 1px solid #30363d;
    border-radius: 13px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 600;
}

QPushButton#CategoryButton:hover {
    border-color: #484f58;
    background-color: #21262d;
}

QPushButton#CategoryButton:checked {
    background-color: #3b82f6;
    border-color: #3b82f6;
    color: #ffffff;
}

QLabel#EmptyLabel {
    color: #8b949e;
    font-size: 13px;
    padding: 24px;
}

/* --- Kart İçi Canlı Parametre Açıklama Satırı & Yardım Butonu --- */
QLabel#FlagInfoLabel {
    background-color: #13171f;
    color: #8b949e;
    border: 1px solid #262c36;
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 11px;
}

QLabel#FlagInfoLabel[active="true"] {
    background-color: #141d2b;
    color: #e6edf3;
    border: 1px solid #2f558a;
}

QPushButton#HelpButton {
    background-color: #21262d;
    color: #c9d1d9;
    border: 1px solid #30363d;
    border-radius: 11px;
    padding: 0px;
    font-size: 12px;
    font-weight: 700;
}

QPushButton#HelpButton:hover {
    background-color: #1d3b6e;
    border-color: #3b82f6;
    color: #ffffff;
}

QPushButton#HelpButton:pressed {
    background-color: #1e40af;
    border-color: #60a5fa;
    color: #ffffff;
}

/* --- Parametre Rehberi Diyaloğu --- */
QDialog#ParamGuideDialog {
    background-color: #0f1117;
    color: #e6edf3;
    font-family: "Segoe UI", "Inter", "Noto Sans", sans-serif;
    font-size: 13px;
}

QFrame#GuideHeaderCard {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
}

QLabel#GuideTitle {
    color: #f0f6fc;
    font-size: 16px;
    font-weight: 700;
}

QLabel#GuideCategory {
    color: #dbeafe;
    background-color: #1d3b6e;
    border: 1px solid #3b82f6;
    border-radius: 9px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#GuideRootBadge {
    color: #fde68a;
    background-color: #3b2314;
    border: 1px solid #d97706;
    border-radius: 9px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#GuideNote {
    background-color: #1f1a12;
    color: #fde68a;
    border: 1px solid #92400e;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 12px;
}

QLabel#GuideSummary {
    color: #c9d1d9;
    font-size: 12px;
}

QLabel#GuideSectionLabel {
    color: #8b949e;
    font-size: 12px;
    font-weight: 700;
}

QTableWidget#ParamGuideTable {
    background-color: #161b22;
    alternate-background-color: #1c2128;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    gridline-color: #262c36;
    font-size: 12px;
}

QTableWidget#ParamGuideTable::item {
    padding: 6px 10px;
    border: none;
}

QHeaderView#ParamGuideHeader::section {
    background-color: #21262d;
    color: #f0f6fc;
    border: none;
    border-bottom: 1px solid #30363d;
    border-right: 1px solid #30363d;
    padding: 6px 10px;
    font-size: 12px;
    font-weight: 700;
}

QHeaderView#ParamGuideHeader::section:last {
    border-right: none;
}

QTableWidget#ParamGuideTable QTableCornerButton::section {
    background-color: #21262d;
    border: none;
}

QLabel#GuideExampleCommand {
    background-color: #0d1117;
    color: #7ee787;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 8px 12px;
    font-family: "DejaVu Sans Mono", "Cascadia Mono", "Consolas", monospace;
    font-size: 12px;
}

QPushButton#GuideCloseButton {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 6px 18px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton#GuideCloseButton:hover {
    background-color: #30363d;
    border-color: #484f58;
}

QPushButton#GuideCloseButton:pressed {
    background-color: #161b22;
}
"""
