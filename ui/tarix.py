# ui/tarix.py  –  Sotuvlar tarixi

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QDialog, QDateEdit, QTextEdit
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
import database as db
from models import format_sum
from ui.styles import COLORS
from datetime import datetime


class SotuvTarixWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.yuklash()

    def setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        top = QHBoxLayout()
        title = QLabel("📋 Sotuvlar tarixi")
        title.setObjectName("title")
        top.addWidget(title)
        top.addStretch()

        top.addWidget(QLabel("Dan:"))
        self.dan = QDateEdit(QDate.currentDate().addDays(-30))
        self.dan.setCalendarPopup(True)
        top.addWidget(self.dan)
        top.addWidget(QLabel("Gacha:"))
        self.gacha = QDateEdit(QDate.currentDate())
        self.gacha.setCalendarPopup(True)
        top.addWidget(self.gacha)

        btn_filtr = QPushButton("🔍 Filtrlash")
        btn_filtr.clicked.connect(self.yuklash)
        top.addWidget(btn_filtr)
        lay.addLayout(top)

        self.jadval = QTableWidget()
        self.jadval.setColumnCount(7)
        self.jadval.setHorizontalHeaderLabels([
            "#", "Mijoz", "Jami", "To'langan", "Qarz", "To'lov turi", "Sana"
        ])
        self.jadval.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.jadval.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.jadval.verticalHeader().setVisible(False)
        self.jadval.setAlternatingRowColors(True)
        self.jadval.setStyleSheet(f"QTableWidget {{ alternate-background-color: {COLORS['card2']}; }}")
        self.jadval.doubleClicked.connect(self.tafsilot_korsatish)
        lay.addWidget(self.jadval)

        self.stat = QLabel("Ikki marta bosing — sotuv tafsilotlarini ko'ring")
        self.stat.setStyleSheet(f"color:{COLORS['text2']};font-size:12px;")
        lay.addWidget(self.stat)

    def yuklash(self):
        dan = self.dan.date().toString("yyyy-MM-dd")
        gacha = self.gacha.date().toString("yyyy-MM-dd")
        data = db.sotuvlar_royxat(dan, gacha)
        self.data = data
        self.jadval.setRowCount(len(data))
        jami_sum = 0
        for row, s in enumerate(data):
            jami_sum += s["jami"]
            tulangan = s["jami"] - s.get("qarz", 0)
            vals = [
                str(row+1),
                s.get("mijoz_nomi") or "Noma'lum",
                format_sum(s["jami"]),
                format_sum(tulangan),
                format_sum(s.get("qarz", 0)),
                s.get("tolov_turi", "Naqd"),
                s["sana"][:16]
            ]
            for col, v in enumerate(vals):
                item = QTableWidgetItem(v)
                item.setData(Qt.UserRole, s["id"])
                self.jadval.setItem(row, col, item)

        self.stat.setText(
            f"Jami {len(data)} ta sotuv | Umumiy summa: {format_sum(jami_sum)}"
        )

    def tafsilot_korsatish(self, index):
        item = self.jadval.item(index.row(), 0)
        if not item:
            return
        sotuv_id = item.data(Qt.UserRole)
        s = self.data[index.row()]
        tafsilot = db.sotuv_tafsilot(sotuv_id)

        dlg = QDialog(self)
        dlg.setWindowTitle(f"🧾 Sotuv #{sotuv_id} tafsiloti")
        dlg.setMinimumSize(420, 380)
        lay = QVBoxLayout(dlg)

        lines = [
            "=" * 42,
            f"       SOTUV #{sotuv_id}",
            "=" * 42,
            f"Sana:   {s['sana'][:16]}",
            f"Mijoz:  {s.get('mijoz_nomi') or 'Noma\\'lum'}",
            f"To'lov: {s.get('tolov_turi','Naqd')}",
            "-" * 42,
        ]
        for t in tafsilot:
            lines.append(f"{t['mahsulot_nomi'][:24]:<24} x{t['soni']}")
            lines.append(f"  {format_sum(t['narxi'])} × {t['soni']} = {format_sum(t['jami'])}")
        lines += [
            "-" * 42,
            f"JAMI:         {format_sum(s['jami'])}",
            f"Qarz:         {format_sum(s.get('qarz',0))}",
            "=" * 42,
        ]

        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setFont(QFont("Courier New", 11))
        txt.setPlainText("\n".join(lines))
        lay.addWidget(txt)

        btn_close = QPushButton("✖ Yopish"); btn_close.setObjectName("btn_gray")
        btn_close.clicked.connect(dlg.accept)
        lay.addWidget(btn_close)
        dlg.exec_()
