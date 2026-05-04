# ui/ombor.py  –  Ombor moduli

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
    QFormLayout, QComboBox, QDoubleSpinBox, QSpinBox,
    QHeaderView, QMessageBox, QAbstractItemView
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor
import database as db
from models import KATEGORIYALAR, format_sum
from ui.styles import COLORS


class MahsulotDialog(QDialog):
    def __init__(self, parent=None, mahsulot=None):
        super().__init__(parent)
        self.mahsulot = mahsulot
        self.setWindowTitle("Mahsulot qo'shish" if not mahsulot else "Mahsulotni tahrirlash")
        self.setMinimumWidth(420)
        self.setup_ui()
        if mahsulot:
            self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        title = QLabel(self.windowTitle())
        title.setFont(QFont("Segoe UI", 15, QFont.Bold))
        title.setStyleSheet(f"color:{COLORS['accent']};margin-bottom:8px;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        self.nomi = QLineEdit(); self.nomi.setPlaceholderText("Mahsulot nomi...")
        self.barcode = QLineEdit(); self.barcode.setPlaceholderText("Barcode (ixtiyoriy)...")
        self.narxi = QDoubleSpinBox()
        self.narxi.setRange(0, 999_999_999); self.narxi.setSuffix(" so'm"); self.narxi.setGroupSeparatorShown(True)
        self.sotish_narxi = QDoubleSpinBox()
        self.sotish_narxi.setRange(0, 999_999_999); self.sotish_narxi.setSuffix(" so'm"); self.sotish_narxi.setGroupSeparatorShown(True)
        self.soni = QSpinBox(); self.soni.setRange(0, 999_999)
        self.kategoriya = QComboBox(); self.kategoriya.addItems(KATEGORIYALAR)

        form.addRow("Nomi *:", self.nomi)
        form.addRow("Barcode:", self.barcode)
        form.addRow("Tannarxi *:", self.narxi)
        form.addRow("Sotish narxi *:", self.sotish_narxi)
        form.addRow("Soni:", self.soni)
        form.addRow("Kategoriya:", self.kategoriya)
        layout.addLayout(form)

        btns = QHBoxLayout()
        btn_save = QPushButton("💾 Saqlash")
        btn_save.setObjectName("btn_success")
        btn_save.clicked.connect(self.accept)
        btn_cancel = QPushButton("✖ Bekor")
        btn_cancel.setObjectName("btn_gray")
        btn_cancel.clicked.connect(self.reject)
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_save)
        layout.addLayout(btns)

    def load_data(self):
        m = self.mahsulot
        self.nomi.setText(m["nomi"])
        self.barcode.setText(m.get("barcode") or "")
        self.narxi.setValue(m["narxi"])
        self.sotish_narxi.setValue(m["sotish_narxi"])
        self.soni.setValue(m["soni"])
        idx = self.kategoriya.findText(m.get("kategoriya", "Umumiy"))
        if idx >= 0:
            self.kategoriya.setCurrentIndex(idx)

    def get_data(self):
        return {
            "nomi": self.nomi.text().strip(),
            "barcode": self.barcode.text().strip(),
            "narxi": self.narxi.value(),
            "sotish_narxi": self.sotish_narxi.value(),
            "soni": self.soni.value(),
            "kategoriya": self.kategoriya.currentText(),
        }

    def validate(self):
        d = self.get_data()
        if not d["nomi"]:
            QMessageBox.warning(self, "Xato", "Mahsulot nomi kiritilishi shart!")
            return False
        if d["narxi"] <= 0:
            QMessageBox.warning(self, "Xato", "Tannarxi 0 dan katta bo'lishi kerak!")
            return False
        if d["sotish_narxi"] <= 0:
            QMessageBox.warning(self, "Xato", "Sotish narxi 0 dan katta bo'lishi kerak!")
            return False
        return True

    def accept(self):
        if self.validate():
            super().accept()


class OmborWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.yuklash()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Sarlavha
        top = QHBoxLayout()
        title = QLabel("📦 Ombor — Mahsulotlar ro'yxati")
        title.setObjectName("title")
        top.addWidget(title)
        top.addStretch()

        self.qidiruv = QLineEdit()
        self.qidiruv.setPlaceholderText("🔍  Qidirish (nom yoki barcode)...")
        self.qidiruv.setMinimumWidth(250)
        self.qidiruv.textChanged.connect(self.qidir)
        top.addWidget(self.qidiruv)

        btn_qosh = QPushButton("➕ Mahsulot qo'shish")
        btn_qosh.setObjectName("btn_success")
        btn_qosh.clicked.connect(self.mahsulot_qosh)
        top.addWidget(btn_qosh)
        layout.addLayout(top)

        # Jadval
        self.jadval = QTableWidget()
        self.jadval.setColumnCount(8)
        self.jadval.setHorizontalHeaderLabels([
            "#", "Nomi", "Barcode", "Tannarxi", "Sotish narxi", "Soni", "Kategoriya", "Amallar"
        ])
        self.jadval.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.jadval.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.jadval.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.jadval.verticalHeader().setVisible(False)
        self.jadval.setAlternatingRowColors(True)
        self.jadval.setStyleSheet(f"""
            QTableWidget {{ alternate-background-color: {COLORS['card2']}; }}
        """)
        layout.addWidget(self.jadval)

        # Pastki stat
        self.stat_label = QLabel()
        self.stat_label.setStyleSheet(f"color:{COLORS['text2']};font-size:12px;")
        layout.addWidget(self.stat_label)

    def yuklash(self, qidiruv=""):
        if qidiruv:
            data = db.mahsulot_qidir(qidiruv)
        else:
            data = db.mahsulotlar_royxat()

        self.jadval.setRowCount(len(data))
        for row, m in enumerate(data):
            items = [
                str(row + 1),
                m["nomi"],
                m.get("barcode") or "—",
                format_sum(m["narxi"]),
                format_sum(m["sotish_narxi"]),
                str(m["soni"]),
                m.get("kategoriya") or "—",
            ]
            for col, val in enumerate(items):
                item = QTableWidgetItem(val)
                item.setData(Qt.UserRole, m["id"])
                if col == 5 and m["soni"] < 5:
                    item.setForeground(QColor(COLORS["danger"]))
                self.jadval.setItem(row, col, item)

            # Amallar
            btn_frame = QWidget()
            btn_lay = QHBoxLayout(btn_frame)
            btn_lay.setContentsMargins(4, 2, 4, 2)
            btn_lay.setSpacing(6)

            btn_edit = QPushButton("✏️")
            btn_edit.setFixedSize(32, 28)
            btn_edit.setObjectName("btn_warning")
            btn_edit.setToolTip("Tahrirlash")
            btn_edit.clicked.connect(lambda _, d=m: self.tahrir(d))

            btn_del = QPushButton("🗑️")
            btn_del.setFixedSize(32, 28)
            btn_del.setObjectName("btn_danger")
            btn_del.setToolTip("O'chirish")
            btn_del.clicked.connect(lambda _, d=m: self.ochirish(d))

            btn_lay.addWidget(btn_edit)
            btn_lay.addWidget(btn_del)
            self.jadval.setCellWidget(row, 7, btn_frame)

        self.jadval.resizeColumnToContents(0)
        self.jadval.resizeColumnToContents(2)
        self.jadval.resizeColumnToContents(7)

        jami = sum(m["soni"] for m in data)
        kam = sum(1 for m in data if m["soni"] < 5)
        self.stat_label.setText(
            f"Jami: {len(data)} ta mahsulot | Ombordagi soni: {jami} ta"
            + (f" | ⚠️ Kam qolgan: {kam} ta" if kam else "")
        )

    def qidir(self, text):
        self.yuklash(text.strip())

    def mahsulot_qosh(self):
        dlg = MahsulotDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            ok, msg = db.mahsulot_qosh(**d)
            if ok:
                QMessageBox.information(self, "Muvaffaqiyat", msg)
                self.yuklash()
            else:
                QMessageBox.warning(self, "Xato", msg)

    def tahrir(self, mahsulot):
        dlg = MahsulotDialog(self, mahsulot)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            ok, msg = db.mahsulot_tahrir(mahsulot["id"], **d)
            if ok:
                self.yuklash()
            else:
                QMessageBox.warning(self, "Xato", msg)

    def ochirish(self, mahsulot):
        reply = QMessageBox.question(
            self, "O'chirish",
            f"'{mahsulot['nomi']}' ni o'chirishni tasdiqlaysizmi?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            db.mahsulot_ochir(mahsulot["id"])
            self.yuklash()
