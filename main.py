#!/usr/bin/env python3
# main.py  –  O'yinchoq magazin POS tizimi — Asosiy fayl

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTabWidget, QStatusBar, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer, QDateTime
from PyQt5.QtGui import QFont, QIcon, QColor, QPalette

import database as db
from ui.styles import MAIN_STYLE, COLORS
from ui.ombor import OmborWidget
from ui.sotuv import SotuvWidget
from ui.kirim_chiqim import KirimWidget, ChiqimWidget
from ui.mijozlar import MijozlarWidget
from ui.statistika import StatistikWidget
from ui.tarix import SotuvTarixWidget


class POSMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        db.init_db()
        self.setWindowTitle("🧸  O'yinchoq Magazin — POS Tizimi")
        self.setMinimumSize(1200, 720)
        self.resize(1400, 820)
        self.setStyleSheet(MAIN_STYLE)
        self.setup_ui()
        self.clock_timer()

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header ──────────────────────────────────────────────
        header = QFrame()
        header.setFixedHeight(58)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {COLORS['sidebar']}, stop:1 #0D2137);
                border-bottom: 2px solid {COLORS['accent']};
            }}
        """)
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(18, 0, 18, 0)

        # Logo + title
        logo = QLabel("🧸")
        logo.setFont(QFont("Segoe UI", 24))
        h_lay.addWidget(logo)

        title_lay = QVBoxLayout()
        title_lay.setSpacing(0)
        title_main = QLabel("O'YINCHOQ MAGAZIN")
        title_main.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title_main.setStyleSheet(f"color:{COLORS['accent']};")
        title_sub = QLabel("Ulgurji savdo — POS tizimi")
        title_sub.setFont(QFont("Segoe UI", 9))
        title_sub.setStyleSheet(f"color:{COLORS['text2']};")
        title_lay.addWidget(title_main)
        title_lay.addWidget(title_sub)
        h_lay.addLayout(title_lay)

        h_lay.addStretch()

        # Sotuv statistikasi (real-time)
        self.today_stat = QLabel()
        self.today_stat.setFont(QFont("Segoe UI", 11))
        self.today_stat.setStyleSheet(f"color:{COLORS['text']};")
        h_lay.addWidget(self.today_stat)
        self.refresh_today_stat()

        h_lay.addSpacing(30)

        # Vaqt
        self.clock_label = QLabel()
        self.clock_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.clock_label.setStyleSheet(f"color:{COLORS['accent']};min-width:160px;")
        self.clock_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        h_lay.addWidget(self.clock_label)

        root.addWidget(header)

        # ── Tabs ────────────────────────────────────────────────
        self.tabs = QTabWidget()
        self.tabs.setTabPosition(QTabWidget.North)

        # Tab widgets
        self.sotuv_w = SotuvWidget()
        self.ombor_w = OmborWidget()
        self.kirim_w = KirimWidget()
        self.chiqim_w = ChiqimWidget()
        self.mijoz_w = MijozlarWidget()
        self.stat_w = StatistikWidget()
        self.tarix_w = SotuvTarixWidget()

        self.tabs.addTab(self.sotuv_w,  "🛒  Sotuv")
        self.tabs.addTab(self.ombor_w,  "📦  Ombor")
        self.tabs.addTab(self.kirim_w,  "💰  Kirim")
        self.tabs.addTab(self.chiqim_w, "📤  Chiqim")
        self.tabs.addTab(self.mijoz_w,  "👤  Mijozlar")
        self.tabs.addTab(self.stat_w,   "📊  Statistika")
        self.tabs.addTab(self.tarix_w,  "📋  Tarix")

        self.tabs.currentChanged.connect(self.tab_ozgardi)
        root.addWidget(self.tabs)

        # ── Status bar ──────────────────────────────────────────
        status = QStatusBar()
        status.setStyleSheet(f"""
            QStatusBar {{
                background: {COLORS['sidebar']};
                color: {COLORS['text2']};
                font-size: 11px;
                border-top: 1px solid {COLORS['border']};
            }}
        """)
        status.showMessage("✅  Tizim tayyor  |  O'yinchoq Magazin POS v1.0  |  SQLite ma'lumotlar bazasi")
        self.setStatusBar(status)

    def clock_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_clock)
        self.timer.start(1000)
        self.update_clock()

    def update_clock(self):
        now = QDateTime.currentDateTime()
        self.clock_label.setText(now.toString("dd.MM.yyyy  HH:mm:ss"))

    def refresh_today_stat(self):
        from datetime import date
        today = str(date.today())
        stat = db.statistika(today, today)
        self.today_stat.setText(
            f"Bugungi sotuv: <b style='color:{COLORS['accent']}'>{int(stat['sotuv']):,}".replace(",", " ") +
            f" so'm</b>   |   Foyda: <b style='color:{COLORS['success']}'>{int(stat['foyda']):,}".replace(",", " ") +
            " so'm</b>"
        )

    def tab_ozgardi(self, idx):
        # Tegishli tab ochilganda ma'lumotlarni yangilash
        if idx == 0:  # Sotuv
            self.sotuv_w.mahsulotlar_yuklash()
            self.sotuv_w.mijozlar_yuklash()
        elif idx == 1:  # Ombor
            self.ombor_w.yuklash()
        elif idx == 2:  # Kirim
            self.kirim_w.yuklash()
        elif idx == 3:  # Chiqim
            self.chiqim_w.yuklash()
        elif idx == 4:  # Mijozlar
            self.mijoz_w.yuklash()
        elif idx == 5:  # Statistika
            self.stat_w.hisobla()
        elif idx == 6:  # Tarix
            self.tarix_w.yuklash()
        self.refresh_today_stat()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Dark palette for native dialogs
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(COLORS["bg"]))
    palette.setColor(QPalette.WindowText, QColor(COLORS["text"]))
    palette.setColor(QPalette.Base, QColor(COLORS["card2"]))
    palette.setColor(QPalette.AlternateBase, QColor(COLORS["card"]))
    palette.setColor(QPalette.Text, QColor(COLORS["text"]))
    palette.setColor(QPalette.Button, QColor(COLORS["sidebar"]))
    palette.setColor(QPalette.ButtonText, QColor(COLORS["text"]))
    palette.setColor(QPalette.Highlight, QColor(COLORS["accent2"]))
    palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    app.setPalette(palette)

    window = POSMainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
