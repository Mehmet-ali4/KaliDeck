"""KaliDeck koyu tema (dark mode) QSS stil tanımları."""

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
    background-color: #161b22;
    color: #e6edf3;
    border: 1px solid #30363d;
    padding: 4px 8px;
    border-radius: 4px;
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
"""
