# ui/mijozlar.py  –  Mijozlar moduli

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
    QFormLayout, QDoubleSpinBox, QHeaderView, QMessageBox,
    QAbstractItemView, QTextEdit, QGroupBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
import database as db
from models import format_sum
from ui.styles import COLORS


class MijozDialog(QDialog):
    def __init__(self, parent=None, mijoz=None):
        super().__init__(parent)
        self.mijoz = mijoz
        self.setWindowTitle("Yangi mijoz" if not mijoz else "Mijozni tahrirlash")
        self.setMinimumWidth(360)
        self.setup_ui()
        if mijoz:
            self.load_data()

    def setup_ui(self):
        lay = QVBoxLayout(self)
        title = QLabel(self.windowTitle())
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet(f"color:{COLORS['accent2']};")
        lay.addWidget(title)

        form = QFormLayout()
        self.ism = QLineEdit(); self.ism.setPlaceholderText("To'liq ism...")
        form.addRow("Ism *:", self.ism)
        self.telefon = QLineEdit(); self.telefon.setPlaceholderText("+998...")
        form.addRow("Telefon:", self.telefon)
        self.manzil = QLineEdit(); self.manzil.setPlaceholderText("Manzil...")
        form.addRow("Manzil:", self.manzil)
        lay.addLayout(form)

        btns = QHBoxLayout()
        btn_save = QPushButton("💾 Saqlash"); btn_save.setObjectName("btn_success")
        btn_save.clicked.connect(self.accept)
        btn_cancel = QPushButton("✖ Bekor"); btn_cancel.setObjectName("btn_gray")
        btn_cancel.clicked.connect(self.reject)
        btns.addWidget(btn_cancel); btns.addWidget(btn_save)
        lay.addLayout(btns)

    def load_data(self):
        self.ism.setText(self.mijoz["ism"])
        self.telefon.setText(self.mijoz.get("telefon") or "")
        self.manzil.setText(self.mijoz.get("manzil") or "")

    def get_data(self):
        return {
            "ism": self.ism.text().strip(),
            "telefon": self.telefon.text().strip(),
            "manzil": self.manzil.text().strip(),
        }

    def accept(self):
        if not self.ism.text().strip():
            QMessageBox.warning(self, "Xato", "Mijoz ismi kiritilishi shart!")
            return
        super().accept()


class TolovDialog(QDialog):
    def __init__(self, parent, mijoz):
        super().__init__(parent)
        self.mijoz = mijoz
        self.setWindowTitle(f"To'lov qabul qilish — {mijoz['ism']}")
        self.setMinimumWidth(340)
        self.setup_ui()

    def setup_ui(self):
        lay = QVBoxLayout(self)
        title = QLabel(f"💳 To'lov: {self.mijoz['ism']}")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet(f"color:{COLORS['accent']};")
        lay.addWidget(title)

        qarz_label = QLabel(f"Joriy qarzi: {format_sum(self.mijoz['qarzi'])}")
        qarz_label.setStyleSheet(f"color:{COLORS['danger']};font-size:13px;font-weight:bold;")
        lay.addWidget(qarz_label)

        form = QFormLayout()
        self.summa = QDoubleSpinBox()
        self.summa.setRange(0, 999_999_999)
        self.summa.setSuffix(" so'm")
        self.summa.setGroupSeparatorShown(True)
        self.summa.setValue(self.mijoz["qarzi"])
        form.addRow("To'lov summasi:", self.summa)
        self.izoh = QLineEdit(); self.izoh.setPlaceholderText("Izoh...")
        form.addRow("Izoh:", self.izoh)
        lay.addLayout(form)

        btns = QHBoxLayout()
        btn_save = QPushButton("✅ Qabul qilish"); btn_save.setObjectName("btn_success")
        btn_save.clicked.connect(self.accept)
        btn_cancel = QPushButton("✖ Bekor"); btn_cancel.setObjectName("btn_gray")
        btn_cancel.clicked.connect(self.reject)
        btns.addWidget(btn_cancel); btns.addWidget(btn_save)
        lay.addLayout(btns)

    def get_data(self):
        return {"summa": self.summa.value(), "izoh": self.izoh.text().strip()}


class MijozlarWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.yuklash()

    def setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        top = QHBoxLayout()
        title = QLabel("👤 Mijozlar bazasi")
        title.setObjectName("title")
        top.addWidget(title)
        top.addStretch()
        self.qidiruv = QLineEdit()
        self.qidiruv.setPlaceholderText("🔍  Qidirish...")
        self.qidiruv.setMinimumWidth(200)
        self.qidiruv.textChanged.connect(self.yuklash)
        top.addWidget(self.qidiruv)
        btn_qosh = QPushButton("➕ Mijoz qo'shish")
        btn_qosh.setObjectName("btn_success")
        btn_qosh.clicked.connect(self.mijoz_qosh)
        top.addWidget(btn_qosh)
        lay.addLayout(top)

        self.jadval = QTableWidget()
        self.jadval.setColumnCount(7)
        self.jadval.setHorizontalHeaderLabels([
            "#", "Ism", "Telefon", "Manzil", "Qarzi", "To'lov", "Tahrir"
        ])
        self.jadval.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.jadval.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.jadval.verticalHeader().setVisible(False)
        self.jadval.setAlternatingRowColors(True)
        self.jadval.setStyleSheet(f"QTableWidget {{ alternate-background-color: {COLORS['card2']}; }}")
        self.jadval.doubleClicked.connect(self.tarix_korsatish)
        lay.addWidget(self.jadval)

        self.stat = QLabel()
        self.stat.setStyleSheet(f"color:{COLORS['text2']};font-size:12px;")
        lay.addWidget(self.stat)

    def yuklash(self, q=""):
        text = q if q else self.qidiruv.text().strip().lower()
        data = db.mijozlar_royxat()
        if text:
            data = [m for m in data if text in m["ism"].lower() or text in (m.get("telefon") or "")]

        self.jadval.setRowCount(len(data))
        jami_qarz = 0
        for row, m in enumerate(data):
            jami_qarz += m["qarzi"]
            vals = [str(row+1), m["ism"], m.get("telefon") or "—",
                    m.get("manzil") or "—", format_sum(m["qarzi"])]
            for col, v in enumerate(vals):
                item = QTableWidgetItem(v)
                item.setData(Qt.UserRole, m)
                if col == 4 and m["qarzi"] > 0:
                    item.setForeground(QColor(COLORS["danger"]))
                self.jadval.setItem(row, col, item)

            # To'lov tugmasi
            btn_tolov = QPushButton("💳 To'lov")
            btn_tolov.setObjectName("btn_success")
            btn_tolov.setEnabled(m["qarzi"] > 0)
            btn_tolov.clicked.connect(lambda _, d=m: self.tolov_qabul(d))
            self.jadval.setCellWidget(row, 5, btn_tolov)

            btn_edit = QPushButton("✏️")
            btn_edit.setFixedSize(36, 28)
            btn_edit.setObjectName("btn_warning")
            btn_edit.clicked.connect(lambda _, d=m: self.tahrir(d))
            self.jadval.setCellWidget(row, 6, btn_edit)

        self.stat.setText(
            f"Jami {len(data)} ta mijoz | Umumiy qarz: {format_sum(jami_qarz)}"
        )

    def mijoz_qosh(self):
        dlg = MijozDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            db.mijoz_qosh(**d)
            self.yuklash()

    def tahrir(self, mijoz):
        dlg = MijozDialog(self, mijoz)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            db.mijoz_tahrir(mijoz["id"], **d)
            self.yuklash()

    def tolov_qabul(self, mijoz):
        dlg = TolovDialog(self, mijoz)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if d["summa"] <= 0:
                QMessageBox.warning(self, "Xato", "To'lov summasi 0 dan katta bo'lishi kerak!")
                return
            db.mijoz_tolov(mijoz["id"], d["summa"], d["izoh"])
            QMessageBox.information(self, "Muvaffaqiyat", f"{format_sum(d['summa'])} qabul qilindi!")
            self.yuklash()

    def tarix_korsatish(self, index):
        item = self.jadval.item(index.row(), 0)
        if not item:
            return
        mijoz = self.jadval.item(index.row(), 1).data(Qt.UserRole)
        if not mijoz:
            return

        dlg = QDialog(self)
        dlg.setWindowTitle(f"📋 {mijoz['ism']} — To'lov tarixi")
        dlg.setMinimumSize(450, 350)
        lay = QVBoxLayout(dlg)

        info = QLabel(f"Mijoz: {mijoz['ism']}  |  Qarzi: {format_sum(mijoz['qarzi'])}")
        info.setStyleSheet(f"font-weight:bold;color:{COLORS['accent']};font-size:13px;")
        lay.addWidget(info)

        jadval = QTableWidget()
        jadval.setColumnCount(3)
        jadval.setHorizontalHeaderLabels(["Summa", "Sana", "Izoh"])
        jadval.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        jadval.setEditTriggers(QAbstractItemView.NoEditTriggers)
        jadval.verticalHeader().setVisible(False)

        tolovlar = db.mijoz_tolovlar(mijoz["id"])
        jadval.setRowCount(len(tolovlar))
        for row, t in enumerate(tolovlar):
            jadval.setItem(row, 0, QTableWidgetItem(format_sum(t["summa"])))
            jadval.setItem(row, 1, QTableWidgetItem(t["sana"][:16]))
            jadval.setItem(row, 2, QTableWidgetItem(t.get("izoh") or ""))
        lay.addWidget(jadval)

        btn_close = QPushButton("✖ Yopish"); btn_close.setObjectName("btn_gray")
        btn_close.clicked.connect(dlg.accept)
        lay.addWidget(btn_close)
        dlg.exec_()
