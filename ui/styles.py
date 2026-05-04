# ui/styles.py  –  Umumiy stil va ranglar

COLORS = {
    "bg": "#0F1923",
    "sidebar": "#151F2E",
    "card": "#1A2535",
    "card2": "#1E2D42",
    "accent": "#00C896",
    "accent2": "#0082FF",
    "accent3": "#FF6B35",
    "text": "#E8F0FE",
    "text2": "#8899AA",
    "border": "#263548",
    "danger": "#FF4757",
    "warning": "#FFA502",
    "success": "#2ED573",
    "white": "#FFFFFF",
}

MAIN_STYLE = f"""
QMainWindow, QWidget {{
    background-color: {COLORS['bg']};
    color: {COLORS['text']};
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}}
QTabWidget::pane {{
    border: 1px solid {COLORS['border']};
    background: {COLORS['card']};
    border-radius: 8px;
}}
QTabBar::tab {{
    background: {COLORS['sidebar']};
    color: {COLORS['text2']};
    padding: 10px 20px;
    border: none;
    font-size: 13px;
    font-weight: bold;
    min-width: 110px;
}}
QTabBar::tab:selected {{
    background: {COLORS['accent']};
    color: #000;
    border-radius: 6px 6px 0 0;
}}
QTabBar::tab:hover:!selected {{
    background: {COLORS['card2']};
    color: {COLORS['text']};
}}
QPushButton {{
    background: {COLORS['accent2']};
    color: white;
    border: none;
    border-radius: 7px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: bold;
}}
QPushButton:hover {{
    background: #0099FF;
}}
QPushButton:pressed {{
    background: #0060CC;
}}
QPushButton#btn_danger {{
    background: {COLORS['danger']};
}}
QPushButton#btn_danger:hover {{
    background: #FF6B7A;
}}
QPushButton#btn_success {{
    background: {COLORS['accent']};
    color: #000;
}}
QPushButton#btn_success:hover {{
    background: #00E5B0;
}}
QPushButton#btn_warning {{
    background: {COLORS['warning']};
    color: #000;
}}
QPushButton#btn_warning:hover {{
    background: #FFB830;
}}
QPushButton#btn_gray {{
    background: {COLORS['card2']};
    color: {COLORS['text']};
}}
QPushButton#btn_gray:hover {{
    background: {COLORS['border']};
}}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit {{
    background: {COLORS['card2']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    selection-background-color: {COLORS['accent2']};
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 1px solid {COLORS['accent']};
}}
QComboBox::drop-down {{
    border: none;
    padding-right: 8px;
}}
QComboBox QAbstractItemView {{
    background: {COLORS['card2']};
    color: {COLORS['text']};
    selection-background-color: {COLORS['accent2']};
    border: 1px solid {COLORS['border']};
}}
QTableWidget {{
    background: {COLORS['card']};
    color: {COLORS['text']};
    gridline-color: {COLORS['border']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    font-size: 12px;
}}
QTableWidget::item {{
    padding: 6px 10px;
}}
QTableWidget::item:selected {{
    background: {COLORS['accent2']};
    color: white;
}}
QHeaderView::section {{
    background: {COLORS['sidebar']};
    color: {COLORS['accent']};
    padding: 8px 10px;
    border: none;
    border-bottom: 2px solid {COLORS['accent']};
    font-weight: bold;
    font-size: 12px;
}}
QScrollBar:vertical {{
    background: {COLORS['card']};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {COLORS['border']};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background: {COLORS['accent2']};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QLabel#title {{
    font-size: 18px;
    font-weight: bold;
    color: {COLORS['accent']};
}}
QLabel#subtitle {{
    font-size: 13px;
    color: {COLORS['text2']};
}}
QGroupBox {{
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    margin-top: 12px;
    padding: 10px;
    font-weight: bold;
    color: {COLORS['accent']};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
}}
QTextEdit {{
    background: {COLORS['card2']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 8px;
    font-size: 12px;
}}
QDialog {{
    background: {COLORS['card']};
}}
QMessageBox {{
    background: {COLORS['card']};
    color: {COLORS['text']};
}}
QSplitter::handle {{
    background: {COLORS['border']};
}}
QDateEdit::drop-down {{
    border: none;
    padding-right: 8px;
}}
"""


def card_style(bg=None):
    bg = bg or COLORS['card']
    return f"""
        background: {bg};
        border: 1px solid {COLORS['border']};
        border-radius: 10px;
        padding: 14px;
    """


def stat_card_html(label, value, color=None):
    color = color or COLORS['accent']
    return f"""
    <div style='background:{COLORS['card2']};border:1px solid {COLORS['border']};
         border-radius:10px;padding:16px;text-align:center;'>
        <div style='font-size:12px;color:{COLORS['text2']};margin-bottom:4px;'>{label}</div>
        <div style='font-size:20px;font-weight:bold;color:{color};'>{value}</div>
    </div>
    """
