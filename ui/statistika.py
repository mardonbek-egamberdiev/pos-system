# ui/statistika.py  –  Statistika moduli

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QComboBox, QDateEdit,
    QHeaderView, QAbstractItemView, QFrame, QGridLayout, QScrollArea
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
import database as db
from models import format_sum
from ui.styles import COLORS
from datetime import date, datetime

try:
    import matplotlib
    matplotlib.use("Qt5Agg")
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    MATPLOTLIB_OK = True
except Exception:
    MATPLOTLIB_OK = False


class StatCard(QFrame):
    def __init__(self, label, value, color=None, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['card2']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
                padding: 6px;
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setSpacing(4)
        lbl = QLabel(label)
        lbl.setStyleSheet(f"color:{COLORS['text2']};font-size:11px;border:none;background:transparent;")
        lbl.setAlignment(Qt.AlignCenter)
        self.val_label = QLabel(value)
        self.val_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        col = color or COLORS["accent"]
        self.val_label.setStyleSheet(f"color:{col};font-size:16px;font-weight:bold;border:none;background:transparent;")
        self.val_label.setAlignment(Qt.AlignCenter)
        lay.addWidget(lbl)
        lay.addWidget(self.val_label)

    def set_value(self, v):
        self.val_label.setText(v)


class StatistikWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.hisobla()

    def setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(16, 16, 16, 16)
        main_lay.setSpacing(12)

        # Sarlavha
        top = QHBoxLayout()
        title = QLabel("📊 Statistika va hisobotlar")
        title.setObjectName("title")
        top.addWidget(title)
        top.addStretch()

        # Davr tanlash
        self.davr = QComboBox()
        self.davr.addItems(["Bugun", "Bu hafta", "Bu oy", "Bu yil", "Boshqa davr"])
        self.davr.currentIndexChanged.connect(self.davr_ozgardi)
        top.addWidget(QLabel("Davr:"))
        top.addWidget(self.davr)

        self.dan = QDateEdit(QDate.currentDate().addDays(-30))
        self.dan.setCalendarPopup(True)
        self.gacha = QDateEdit(QDate.currentDate())
        self.gacha.setCalendarPopup(True)
        self.dan.setVisible(False)
        self.gacha.setVisible(False)
        top.addWidget(self.dan)
        top.addWidget(QLabel("—"))
        top.addWidget(self.gacha)

        btn_hisob = QPushButton("🔄 Yangilash")
        btn_hisob.clicked.connect(self.hisobla)
        top.addWidget(btn_hisob)
        main_lay.addLayout(top)

        # Stat kartalar
        cards_lay = QGridLayout()
        cards_lay.setSpacing(10)
        self.card_sotuv = StatCard("Sotuv", "0 so'm", COLORS["accent"])
        self.card_chiqim = StatCard("Xarajatlar", "0 so'm", COLORS["danger"])
        self.card_foyda = StatCard("Sof foyda", "0 so'm", COLORS["success"])
        self.card_tannarx = StatCard("Tannarx", "0 so'm", COLORS["warning"])
        self.card_sotuv_soni = StatCard("Sotuvlar soni", "0", COLORS["accent2"])
        self.card_mijoz = StatCard("Mijozlar", "0", COLORS["text"])

        cards_lay.addWidget(self.card_sotuv, 0, 0)
        cards_lay.addWidget(self.card_chiqim, 0, 1)
        cards_lay.addWidget(self.card_foyda, 0, 2)
        cards_lay.addWidget(self.card_tannarx, 0, 3)
        cards_lay.addWidget(self.card_sotuv_soni, 0, 4)
        cards_lay.addWidget(self.card_mijoz, 0, 5)
        main_lay.addLayout(cards_lay)

        # Grafik + Top mahsulotlar
        bottom = QHBoxLayout()
        bottom.setSpacing(12)

        # Grafik
        self.grafik_frame = QFrame()
        self.grafik_frame.setStyleSheet(f"background:{COLORS['card']};border:1px solid {COLORS['border']};border-radius:10px;")
        self.grafik_lay = QVBoxLayout(self.grafik_frame)
        self.grafik_lay.setContentsMargins(8, 8, 8, 8)

        if MATPLOTLIB_OK:
            self.fig = Figure(figsize=(7, 3.5), facecolor=COLORS["card"])
            self.canvas = FigureCanvas(self.fig)
            self.grafik_lay.addWidget(self.canvas)
        else:
            lbl = QLabel("Grafik uchun matplotlib o'rnating:\npip install matplotlib")
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet(f"color:{COLORS['text2']};font-size:13px;")
            self.grafik_lay.addWidget(lbl)

        bottom.addWidget(self.grafik_frame, 3)

        # Top mahsulotlar
        right_panel = QFrame()
        right_panel.setStyleSheet(f"background:{COLORS['card']};border:1px solid {COLORS['border']};border-radius:10px;")
        rp_lay = QVBoxLayout(right_panel)
        rp_lay.setContentsMargins(10, 10, 10, 10)
        top_title = QLabel("🏆 Eng ko'p sotilgan mahsulotlar")
        top_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        top_title.setStyleSheet(f"color:{COLORS['accent']};border:none;background:transparent;")
        rp_lay.addWidget(top_title)

        self.top_jadval = QTableWidget()
        self.top_jadval.setColumnCount(3)
        self.top_jadval.setHorizontalHeaderLabels(["Mahsulot", "Soni", "Summa"])
        self.top_jadval.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.top_jadval.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.top_jadval.verticalHeader().setVisible(False)
        self.top_jadval.setStyleSheet(f"background:{COLORS['card']};border:none;")
        rp_lay.addWidget(self.top_jadval)

        bottom.addWidget(right_panel, 2)
        main_lay.addLayout(bottom)

    def davr_ozgardi(self, idx):
        boshqa = (idx == 4)
        self.dan.setVisible(boshqa)
        self.gacha.setVisible(boshqa)
        self.hisobla()

    def get_sana_oraliq(self):
        today = date.today()
        idx = self.davr.currentIndex()
        if idx == 0:   # Bugun
            return str(today), str(today)
        elif idx == 1: # Bu hafta
            dan = today.replace(day=today.day - today.weekday())
            return str(dan), str(today)
        elif idx == 2: # Bu oy
            return str(today.replace(day=1)), str(today)
        elif idx == 3: # Bu yil
            return str(today.replace(month=1, day=1)), str(today)
        else:          # Boshqa
            return (self.dan.date().toString("yyyy-MM-dd"),
                    self.gacha.date().toString("yyyy-MM-dd"))

    def hisobla(self):
        dan, gacha = self.get_sana_oraliq()
        stat = db.statistika(dan, gacha)

        self.card_sotuv.set_value(format_sum(stat["sotuv"]))
        self.card_chiqim.set_value(format_sum(stat["chiqim"]))
        foyda = stat["foyda"]
        self.card_foyda.set_value(format_sum(foyda))
        self.card_foyda.val_label.setStyleSheet(
            f"color:{COLORS['success'] if foyda >= 0 else COLORS['danger']};font-weight:bold;border:none;background:transparent;"
        )
        self.card_tannarx.set_value(format_sum(stat["tannarx"]))

        sotuvlar = db.sotuvlar_royxat(dan, gacha)
        self.card_sotuv_soni.set_value(str(len(sotuvlar)))

        mijozlar = db.mijozlar_royxat()
        self.card_mijoz.set_value(str(len(mijozlar)))

        # Top mahsulotlar
        top = stat["top_mahsulotlar"]
        self.top_jadval.setRowCount(len(top))
        for row, t in enumerate(top):
            self.top_jadval.setItem(row, 0, QTableWidgetItem(t["nomi"]))
            self.top_jadval.setItem(row, 1, QTableWidgetItem(str(t["jami_soni"])))
            self.top_jadval.setItem(row, 2, QTableWidgetItem(format_sum(t["jami_summa"])))

        # Grafik
        if MATPLOTLIB_OK:
            self.grafik_chizish(stat["kunlik"], dan, gacha)

    def grafik_chizish(self, kunlik, dan, gacha):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor(COLORS["card2"])
        self.fig.patch.set_facecolor(COLORS["card"])

        if kunlik:
            kunlar = [k["kun"][5:] for k in kunlik]  # MM-DD
            summalar = [k["summa"] for k in kunlik]
            bars = ax.bar(kunlar, summalar, color=COLORS["accent"], alpha=0.85, width=0.6)
            ax.set_title("Kunlik savdo", color=COLORS["text"], fontsize=11, pad=8)
            ax.tick_params(colors=COLORS["text2"], labelsize=8)
            ax.spines[:].set_color(COLORS["border"])
            ax.yaxis.set_major_formatter(
                matplotlib.ticker.FuncFormatter(lambda x, _: f"{int(x):,}".replace(",", " "))
            )
            if len(kunlar) > 15:
                ax.set_xticks(ax.get_xticks()[::2])
            # Qiymat yozuv
            for bar in bars:
                h = bar.get_height()
                if h > 0:
                    ax.text(bar.get_x() + bar.get_width()/2, h,
                            f"{int(h):,}".replace(",", " "),
                            ha='center', va='bottom', fontsize=7,
                            color=COLORS["text"], rotation=45)
        else:
            ax.text(0.5, 0.5, "Ma'lumot yo'q", ha='center', va='center',
                    color=COLORS["text2"], fontsize=13, transform=ax.transAxes)
            ax.set_title("Kunlik savdo", color=COLORS["text"], fontsize=11)

        self.fig.tight_layout()
        self.canvas.draw()


try:
    import matplotlib.ticker
except Exception:
    pass
