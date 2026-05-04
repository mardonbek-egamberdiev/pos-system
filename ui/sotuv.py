# ui/sotuv.py  –  Sotuv moduli (POS kassa)

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
    QComboBox, QSpinBox, QDoubleSpinBox, QHeaderView,
    QMessageBox, QAbstractItemView, QGroupBox, QTextEdit,
    QSplitter, QFrame, QFormLayout
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor
from datetime import datetime
import database as db
from models import Savat, SavatItem, format_sum, TOLOV_TURLARI
from ui.styles import COLORS


class SotuvWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.savat = Savat()
        self.setup_ui()
        self.mahsulotlar_yuklash()
        self.mijozlar_yuklash()

    def setup_ui(self):
        main = QHBoxLayout(self)
        main.setContentsMargins(12, 12, 12, 12)
        main.setSpacing(12)

        splitter = QSplitter(Qt.Horizontal)

        # ── Chap panel: Mahsulotlar ─────────────────────────
        left = QWidget()
        left_lay = QVBoxLayout(left)
        left_lay.setContentsMargins(0, 0, 0, 0)
        left_lay.setSpacing(8)

        # Qidiruv + barcode
        search_row = QHBoxLayout()
        self.qidiruv = QLineEdit()
        self.qidiruv.setPlaceholderText("🔍  Mahsulot nomi yoki barcode...")
        self.qidiruv.textChanged.connect(self.mahsulotlar_yuklash)
        self.qidiruv.returnPressed.connect(self.barcode_qidir)
        search_row.addWidget(self.qidiruv)
        left_lay.addLayout(search_row)

        # Mahsulotlar jadvali
        self.m_jadval = QTableWidget()
        self.m_jadval.setColumnCount(5)
        self.m_jadval.setHorizontalHeaderLabels(["Nomi", "Barcode", "Narxi", "Ombor", ""])
        self.m_jadval.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.m_jadval.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.m_jadval.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.m_jadval.verticalHeader().setVisible(False)
        self.m_jadval.setAlternatingRowColors(True)
        self.m_jadval.setStyleSheet(f"QTableWidget {{ alternate-background-color: {COLORS['card2']}; }}")
        self.m_jadval.doubleClicked.connect(self.savatga_qosh_jadvaldan)
        left_lay.addWidget(self.m_jadval)

        splitter.addWidget(left)

        # ── O'ng panel: Savat ───────────────────────────────
        right = QWidget()
        right_lay = QVBoxLayout(right)
        right_lay.setContentsMargins(0, 0, 0, 0)
        right_lay.setSpacing(8)

        cart_title = QLabel("🛒  Savat")
        cart_title.setObjectName("title")
        right_lay.addWidget(cart_title)

        # Savat jadvali
        self.savat_jadval = QTableWidget()
        self.savat_jadval.setColumnCount(5)
        self.savat_jadval.setHorizontalHeaderLabels(["Mahsulot", "Soni", "Narxi", "Jami", ""])
        self.savat_jadval.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.savat_jadval.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.savat_jadval.verticalHeader().setVisible(False)
        right_lay.addWidget(self.savat_jadval)

        # Jami
        jami_frame = QFrame()
        jami_frame.setStyleSheet(f"background:{COLORS['card2']};border-radius:8px;padding:8px;")
        jami_lay = QVBoxLayout(jami_frame)

        self.jami_label = QLabel("JAMI: 0 so'm")
        self.jami_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.jami_label.setStyleSheet(f"color:{COLORS['accent']};")
        self.jami_label.setAlignment(Qt.AlignCenter)
        jami_lay.addWidget(self.jami_label)
        right_lay.addWidget(jami_frame)

        # Mijoz va to'lov
        form_group = QGroupBox("To'lov ma'lumotlari")
        form_lay = QFormLayout(form_group)
        self.mijoz_combo = QComboBox()
        self.mijoz_combo.setMinimumWidth(200)
        form_lay.addRow("Mijoz:", self.mijoz_combo)

        self.tolov_turi = QComboBox()
        self.tolov_turi.addItems(TOLOV_TURLARI)
        self.tolov_turi.currentTextChanged.connect(self.tolov_turi_ozgardi)
        form_lay.addRow("To'lov turi:", self.tolov_turi)

        self.tolov_summa = QDoubleSpinBox()
        self.tolov_summa.setRange(0, 999_999_999)
        self.tolov_summa.setSuffix(" so'm")
        self.tolov_summa.setGroupSeparatorShown(True)
        form_lay.addRow("To'langan:", self.tolov_summa)

        self.qarz_label = QLabel("Qarz: 0 so'm")
        self.qarz_label.setStyleSheet(f"color:{COLORS['danger']};font-weight:bold;")
        form_lay.addRow("Qarz:", self.qarz_label)

        self.tolov_summa.valueChanged.connect(self.qarz_hisob)
        right_lay.addWidget(form_group)

        # Tugmalar
        btn_row = QHBoxLayout()
        btn_tozala = QPushButton("🗑️ Savatni tozalash")
        btn_tozala.setObjectName("btn_danger")
        btn_tozala.clicked.connect(self.savat_tozala)

        btn_yakunla = QPushButton("✅ Sotuvni yakunlash")
        btn_yakunla.setObjectName("btn_success")
        btn_yakunla.setMinimumHeight(45)
        f = btn_yakunla.font()
        f.setPointSize(14)
        btn_yakunla.setFont(f)
        btn_yakunla.clicked.connect(self.sotuv_yakunla)

        btn_row.addWidget(btn_tozala)
        btn_row.addWidget(btn_yakunla, 2)
        right_lay.addLayout(btn_row)

        splitter.addWidget(right)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)

        main.addWidget(splitter)

    def mahsulotlar_yuklash(self, qidiruv=""):
        text = qidiruv if qidiruv else self.qidiruv.text().strip()
        if text:
            data = db.mahsulot_qidir(text)
        else:
            data = db.mahsulotlar_royxat()

        self.m_jadval.setRowCount(len(data))
        for row, m in enumerate(data):
            self.m_jadval.setItem(row, 0, QTableWidgetItem(m["nomi"]))
            self.m_jadval.setItem(row, 1, QTableWidgetItem(m.get("barcode") or "—"))
            self.m_jadval.setItem(row, 2, QTableWidgetItem(format_sum(m["sotish_narxi"])))
            soni_item = QTableWidgetItem(str(m["soni"]))
            if m["soni"] < 5:
                soni_item.setForeground(QColor(COLORS["danger"]))
            self.m_jadval.setItem(row, 3, soni_item)

            btn = QPushButton("➕")
            btn.setFixedSize(36, 28)
            btn.setObjectName("btn_success")
            btn.clicked.connect(lambda _, d=m: self.savatga_qosh(d))
            self.m_jadval.setCellWidget(row, 4, btn)
            for col in range(4):
                if self.m_jadval.item(row, col):
                    self.m_jadval.item(row, col).setData(Qt.UserRole, m)

        self.m_jadval.resizeColumnToContents(1)
        self.m_jadval.resizeColumnToContents(2)
        self.m_jadval.resizeColumnToContents(3)
        self.m_jadval.resizeColumnToContents(4)

    def mijozlar_yuklash(self):
        self.mijoz_combo.clear()
        self.mijoz_combo.addItem("— Mijoz tanlanmagan —", None)
        for m in db.mijozlar_royxat():
            self.mijoz_combo.addItem(f"{m['ism']} ({m['telefon']})", m["id"])

    def barcode_qidir(self):
        text = self.qidiruv.text().strip()
        mahsulot = db.barcode_qidir(text)
        if mahsulot:
            self.savatga_qosh(mahsulot)
            self.qidiruv.clear()
        else:
            self.mahsulotlar_yuklash(text)

    def savatga_qosh_jadvaldan(self, index):
        item = self.m_jadval.item(index.row(), 0)
        if item:
            m = item.data(Qt.UserRole)
            if m:
                self.savatga_qosh(m)

    def savatga_qosh(self, mahsulot):
        mevjud_soni = mahsulot["soni"]
        savat_soni = sum(i.soni for i in self.savat.items if i.mahsulot_id == mahsulot["id"])

        if savat_soni >= mevjud_soni:
            QMessageBox.warning(self, "Xato", f"Omborda '{mahsulot['nomi']}' yetarli emas!\nQolgan: {mevjud_soni} ta")
            return

        item = SavatItem(
            mahsulot_id=mahsulot["id"],
            nomi=mahsulot["nomi"],
            soni=1,
            narxi=mahsulot["sotish_narxi"]
        )
        self.savat.qosh(item)
        self.savat_yangilash()

    def savat_yangilash(self):
        self.savat_jadval.setRowCount(len(self.savat.items))
        for row, item in enumerate(self.savat.items):
            self.savat_jadval.setItem(row, 0, QTableWidgetItem(item.nomi))

            soni_spin = QSpinBox()
            soni_spin.setRange(1, 9999)
            soni_spin.setValue(item.soni)
            soni_spin.setStyleSheet("background:#1A2535;color:white;border:none;")
            soni_spin.valueChanged.connect(lambda v, i=item: self._soni_ozgardi(i, v))
            self.savat_jadval.setCellWidget(row, 1, soni_spin)

            self.savat_jadval.setItem(row, 2, QTableWidgetItem(format_sum(item.narxi)))
            self.savat_jadval.setItem(row, 3, QTableWidgetItem(format_sum(item.jami)))

            btn_del = QPushButton("🗑")
            btn_del.setFixedSize(32, 28)
            btn_del.setObjectName("btn_danger")
            btn_del.clicked.connect(lambda _, i=item: self._savat_ochir(i.mahsulot_id))
            self.savat_jadval.setCellWidget(row, 4, btn_del)

        self.jami_label.setText(f"JAMI: {format_sum(self.savat.jami)}")
        self.tolov_summa.setValue(self.savat.jami)
        self.qarz_hisob()

    def _soni_ozgardi(self, item, val):
        item.soni = val
        row = self.savat.items.index(item)
        self.savat_jadval.setItem(row, 3, QTableWidgetItem(format_sum(item.jami)))
        self.jami_label.setText(f"JAMI: {format_sum(self.savat.jami)}")
        self.qarz_hisob()

    def _savat_ochir(self, mahsulot_id):
        self.savat.ochir(mahsulot_id)
        self.savat_yangilash()

    def savat_tozala(self):
        if not self.savat.bosh:
            r = QMessageBox.question(self, "Tozalash", "Savatni tozalashni tasdiqlaysizmi?",
                                     QMessageBox.Yes | QMessageBox.No)
            if r == QMessageBox.Yes:
                self.savat.tozala()
                self.savat_yangilash()

    def tolov_turi_ozgardi(self, tur):
        self.tolov_summa.setEnabled(tur in ("Naqd", "Plastik karta", "Aralash"))

    def qarz_hisob(self):
        jami = self.savat.jami
        tulangan = self.tolov_summa.value()
        qarz = max(0, jami - tulangan)
        self.qarz_label.setText(format_sum(qarz))
        if qarz > 0:
            self.qarz_label.setStyleSheet(f"color:{COLORS['danger']};font-weight:bold;")
        else:
            self.qarz_label.setStyleSheet(f"color:{COLORS['success']};font-weight:bold;")

    def sotuv_yakunla(self):
        if self.savat.bosh:
            QMessageBox.warning(self, "Xato", "Savat bo'sh! Avval mahsulot qo'shing.")
            return

        jami = self.savat.jami
        tulangan = self.tolov_summa.value()
        tolov_turi = self.tolov_turi.currentText()
        qarz = max(0, jami - tulangan)

        mijoz_id = self.mijoz_combo.currentData()

        if qarz > 0 and not mijoz_id:
            QMessageBox.warning(self, "Xato",
                                "Qarzga sotish uchun mijozni tanlang!")
            return

        # Ombor tekshiruvi
        for item in self.savat.items:
            m_list = db.mahsulot_qidir(item.nomi)
            m = next((x for x in m_list if x["id"] == item.mahsulot_id), None)
            if m and m["soni"] < item.soni:
                QMessageBox.warning(self, "Xato",
                                    f"'{item.nomi}' omborda yetarli emas!\n"
                                    f"Talab: {item.soni} ta, Mavjud: {m['soni']} ta")
                return

        sotuv_id = db.sotuv_saqlash(
            savat=self.savat.dict_list(),
            mijoz_id=mijoz_id,
            tolov_turi=tolov_turi,
            qarz=qarz
        )

        self.chek_chiqar(sotuv_id, jami, tulangan, qarz, tolov_turi)
        self.savat.tozala()
        self.savat_yangilash()
        self.mahsulotlar_yuklash()
        self.mijozlar_yuklash()

    def chek_chiqar(self, sotuv_id, jami, tulangan, qarz, tolov_turi):
        dlg = QDialog(self)
        dlg.setWindowTitle(f"🧾 Chek #{sotuv_id}")
        dlg.setMinimumWidth(380)
        lay = QVBoxLayout(dlg)

        now = datetime.now().strftime("%d.%m.%Y %H:%M")
        chek_lines = [
            "=" * 40,
            "    🧸  O'YINCHOQ MAGAZIN  🧸",
            "       Ulgurji savdo markazi",
            "=" * 40,
            f"Chek №: {sotuv_id}",
            f"Sana:   {now}",
            "-" * 40,
        ]

        tafsilot = db.sotuv_tafsilot(sotuv_id)
        for t in tafsilot:
            chek_lines.append(f"{t['mahsulot_nomi'][:22]:<22} x{t['soni']}")
            chek_lines.append(f"  {format_sum(t['narxi'])} × {t['soni']} = {format_sum(t['jami'])}")

        chek_lines += [
            "-" * 40,
            f"JAMI:         {format_sum(jami)}",
            f"To'langan:    {format_sum(tulangan)}  ({tolov_turi})",
        ]
        if qarz > 0:
            chek_lines.append(f"QARZ:         {format_sum(qarz)}")
        chek_lines += [
            "=" * 40,
            "   Xarid uchun rahmat! 🙏",
            "=" * 40,
        ]

        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setFont(QFont("Courier New", 11))
        txt.setPlainText("\n".join(chek_lines))
        txt.setMinimumHeight(300)
        lay.addWidget(txt)

        btn_close = QPushButton("✖ Yopish")
        btn_close.setObjectName("btn_gray")
        btn_close.clicked.connect(dlg.accept)
        lay.addWidget(btn_close)

        dlg.exec_()
