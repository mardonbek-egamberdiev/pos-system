# ui/kirim_chiqim.py  –  Kirim va Chiqim modullari

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
    QFormLayout, QComboBox, QDoubleSpinBox, QSpinBox,
    QHeaderView, QMessageBox, QAbstractItemView, QDateEdit, QGroupBox
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
import database as db
from models import CHIQIM_KATEGORIYALAR, format_sum
from ui.styles import COLORS
from datetime import date


class KirimWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.yuklash()

    def setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        # Sarlavha + tugma
        top = QHBoxLayout()
        title = QLabel("💰 Kirim — Mahsulot qabul qilish")
        title.setObjectName("title")
        top.addWidget(title)
        top.addStretch()
        btn_qosh = QPushButton("➕ Yangi kirim")
        btn_qosh.setObjectName("btn_success")
        btn_qosh.clicked.connect(self.kirim_qosh)
        top.addWidget(btn_qosh)
        lay.addLayout(top)

        # Filtr
        filtr = QHBoxLayout()
        filtr.addWidget(QLabel("Dan:"))
        self.dan = QDateEdit(QDate.currentDate().addDays(-30))
        self.dan.setCalendarPopup(True)
        filtr.addWidget(self.dan)
        filtr.addWidget(QLabel("Gacha:"))
        self.gacha = QDateEdit(QDate.currentDate())
        self.gacha.setCalendarPopup(True)
        filtr.addWidget(self.gacha)
        btn_filtr = QPushButton("🔍 Filtrlash")
        btn_filtr.clicked.connect(self.yuklash)
        filtr.addWidget(btn_filtr)
        filtr.addStretch()
        lay.addLayout(filtr)

        # Jadval
        self.jadval = QTableWidget()
        self.jadval.setColumnCount(6)
        self.jadval.setHorizontalHeaderLabels([
            "#", "Mahsulot", "Soni", "Narxi", "Yetkazuvchi", "Sana"
        ])
        self.jadval.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.jadval.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.jadval.verticalHeader().setVisible(False)
        self.jadval.setAlternatingRowColors(True)
        self.jadval.setStyleSheet(f"QTableWidget {{ alternate-background-color: {COLORS['card2']}; }}")
        lay.addWidget(self.jadval)

        self.stat = QLabel()
        self.stat.setStyleSheet(f"color:{COLORS['text2']};font-size:12px;")
        lay.addWidget(self.stat)

    def yuklash(self):
        dan = self.dan.date().toString("yyyy-MM-dd")
        gacha = self.gacha.date().toString("yyyy-MM-dd")
        data = db.kirimlar_royxat(dan, gacha)
        self.jadval.setRowCount(len(data))
        jami = 0
        for row, k in enumerate(data):
            summa = k["soni"] * k["narxi"]
            jami += summa
            vals = [str(row+1), k.get("mahsulot_nomi","?"), str(k["soni"]),
                    format_sum(k["narxi"]), k.get("yetkazuvchi","—"), k["sana"][:16]]
            for col, v in enumerate(vals):
                self.jadval.setItem(row, col, QTableWidgetItem(v))
        self.stat.setText(f"Jami {len(data)} ta kirim | Umumiy xarajat: {format_sum(jami)}")

    def kirim_qosh(self):
        dlg = KirimDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d["mahsulot_id"]:
                QMessageBox.warning(self, "Xato", "Mahsulot tanlanmadi!")
                return
            db.kirim_qosh(**d)
            QMessageBox.information(self, "Muvaffaqiyat", "Kirim muvaffaqiyatli qo'shildi!")
            self.yuklash()


class KirimDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Yangi kirim")
        self.setMinimumWidth(400)
        self.setup_ui()

    def setup_ui(self):
        lay = QVBoxLayout(self)
        title = QLabel("💰 Yangi kirim")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet(f"color:{COLORS['accent']};")
        lay.addWidget(title)

        form = QFormLayout()
        self.mahsulot_combo = QComboBox()
        self.mahsulot_combo.setMinimumWidth(250)
        self.mahsulotlar = db.mahsulotlar_royxat()
        for m in self.mahsulotlar:
            self.mahsulot_combo.addItem(m["nomi"], m["id"])
        form.addRow("Mahsulot:", self.mahsulot_combo)

        self.soni = QSpinBox(); self.soni.setRange(1, 999_999)
        form.addRow("Soni:", self.soni)

        self.narxi = QDoubleSpinBox()
        self.narxi.setRange(0, 999_999_999); self.narxi.setSuffix(" so'm"); self.narxi.setGroupSeparatorShown(True)
        form.addRow("Tannarxi:", self.narxi)

        self.yetkazuvchi = QLineEdit(); self.yetkazuvchi.setPlaceholderText("Yetkazuvchi nomi...")
        form.addRow("Yetkazuvchi:", self.yetkazuvchi)

        self.izoh = QLineEdit(); self.izoh.setPlaceholderText("Izoh...")
        form.addRow("Izoh:", self.izoh)
        lay.addLayout(form)

        btns = QHBoxLayout()
        btn_save = QPushButton("💾 Saqlash"); btn_save.setObjectName("btn_success")
        btn_save.clicked.connect(self.accept)
        btn_cancel = QPushButton("✖ Bekor"); btn_cancel.setObjectName("btn_gray")
        btn_cancel.clicked.connect(self.reject)
        btns.addWidget(btn_cancel); btns.addWidget(btn_save)
        lay.addLayout(btns)

    def get_data(self):
        return {
            "mahsulot_id": self.mahsulot_combo.currentData(),
            "soni": self.soni.value(),
            "narxi": self.narxi.value(),
            "yetkazuvchi": self.yetkazuvchi.text().strip(),
            "izoh": self.izoh.text().strip(),
        }


# ─────────────────────────────────────────────────────────────

class ChiqimWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.yuklash()

    def setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        top = QHBoxLayout()
        title = QLabel("📤 Chiqim — Xarajatlar")
        title.setObjectName("title")
        top.addWidget(title)
        top.addStretch()
        btn_qosh = QPushButton("➕ Xarajat qo'shish")
        btn_qosh.setObjectName("btn_danger")
        btn_qosh.clicked.connect(self.chiqim_qosh)
        top.addWidget(btn_qosh)
        lay.addLayout(top)

        filtr = QHBoxLayout()
        filtr.addWidget(QLabel("Dan:"))
        self.dan = QDateEdit(QDate.currentDate().addDays(-30))
        self.dan.setCalendarPopup(True)
        filtr.addWidget(self.dan)
        filtr.addWidget(QLabel("Gacha:"))
        self.gacha = QDateEdit(QDate.currentDate())
        self.gacha.setCalendarPopup(True)
        filtr.addWidget(self.gacha)
        btn_filtr = QPushButton("🔍 Filtrlash")
        btn_filtr.clicked.connect(self.yuklash)
        filtr.addWidget(btn_filtr)
        filtr.addStretch()
        lay.addLayout(filtr)

        self.jadval = QTableWidget()
        self.jadval.setColumnCount(5)
        self.jadval.setHorizontalHeaderLabels(["#", "Nomi", "Kategoriya", "Summa", "Sana"])
        self.jadval.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.jadval.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.jadval.verticalHeader().setVisible(False)
        self.jadval.setAlternatingRowColors(True)
        self.jadval.setStyleSheet(f"QTableWidget {{ alternate-background-color: {COLORS['card2']}; }}")
        lay.addWidget(self.jadval)

        self.stat = QLabel()
        self.stat.setStyleSheet(f"color:{COLORS['text2']};font-size:12px;")
        lay.addWidget(self.stat)

    def yuklash(self):
        dan = self.dan.date().toString("yyyy-MM-dd")
        gacha = self.gacha.date().toString("yyyy-MM-dd")
        data = db.chiqimlar_royxat(dan, gacha)
        self.jadval.setRowCount(len(data))
        jami = 0
        for row, c in enumerate(data):
            jami += c["summa"]
            vals = [str(row+1), c["nomi"], c.get("kategoriya","—"),
                    format_sum(c["summa"]), c["sana"][:16]]
            for col, v in enumerate(vals):
                self.jadval.setItem(row, col, QTableWidgetItem(v))
        self.stat.setText(f"Jami {len(data)} ta xarajat | Umumiy: {format_sum(jami)}")

    def chiqim_qosh(self):
        dlg = ChiqimDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d["nomi"]:
                QMessageBox.warning(self, "Xato", "Xarajat nomi kiritilishi shart!")
                return
            db.chiqim_qosh(**d)
            QMessageBox.information(self, "Muvaffaqiyat", "Xarajat qo'shildi!")
            self.yuklash()


class ChiqimDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Xarajat qo'shish")
        self.setMinimumWidth(380)
        self.setup_ui()

    def setup_ui(self):
        lay = QVBoxLayout(self)
        title = QLabel("📤 Xarajat qo'shish")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet(f"color:{COLORS['danger']};")
        lay.addWidget(title)

        form = QFormLayout()
        self.nomi = QLineEdit(); self.nomi.setPlaceholderText("Xarajat nomi...")
        form.addRow("Nomi *:", self.nomi)

        self.summa = QDoubleSpinBox()
        self.summa.setRange(0, 999_999_999); self.summa.setSuffix(" so'm"); self.summa.setGroupSeparatorShown(True)
        form.addRow("Summa *:", self.summa)

        self.kategoriya = QComboBox()
        self.kategoriya.addItems(CHIQIM_KATEGORIYALAR)
        form.addRow("Kategoriya:", self.kategoriya)

        self.izoh = QLineEdit(); self.izoh.setPlaceholderText("Izoh...")
        form.addRow("Izoh:", self.izoh)
        lay.addLayout(form)

        btns = QHBoxLayout()
        btn_save = QPushButton("💾 Saqlash"); btn_save.setObjectName("btn_danger")
        btn_save.clicked.connect(self.accept)
        btn_cancel = QPushButton("✖ Bekor"); btn_cancel.setObjectName("btn_gray")
        btn_cancel.clicked.connect(self.reject)
        btns.addWidget(btn_cancel); btns.addWidget(btn_save)
        lay.addLayout(btns)

    def get_data(self):
        return {
            "nomi": self.nomi.text().strip(),
            "summa": self.summa.value(),
            "kategoriya": self.kategoriya.currentText(),
            "izoh": self.izoh.text().strip(),
        }
