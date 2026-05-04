# 🧸 O'yinchoq Magazin — POS Tizimi

Ulgurji savdo uchun to'liq Point of Sale tizimi. O'zbek tilida.

## 📦 O'rnatish

```bash
pip install PyQt5 matplotlib
```

## 🚀 Ishga tushirish

```bash
cd pos_system
python main.py
```

## 📁 Fayl strukturasi

```
pos_system/
├── main.py          ← Asosiy fayl (ishga shu yerdan tushiriladi)
├── database.py      ← SQLite bilan ishlash
├── models.py        ← Ma'lumot modellari
├── stats.py         ← Statistika yordamchi funksiyalar
├── requirements.txt ← Kerakli kutubxonalar
├── pos_data.db      ← Ma'lumotlar bazasi (avtomatik yaratiladi)
└── ui/
    ├── styles.py    ← Rang va dizayn
    ├── ombor.py     ← Mahsulotlar moduli
    ├── sotuv.py     ← Kassa / sotuv moduli
    ├── kirim_chiqim.py  ← Kirim va xarajatlar
    ├── mijozlar.py  ← Mijozlar bazasi
    ├── statistika.py    ← Grafiklar va hisobotlar
    └── tarix.py     ← Sotuvlar tarixi
```

## ✅ Imkoniyatlar

| Modul       | Imkoniyatlar |
|-------------|-------------|
| 📦 Ombor    | Qo'shish, tahrir, o'chirish, barcode, qidiruv |
| 🛒 Sotuv    | Savat, barcode skan, chek, qarz hisobi |
| 💰 Kirim    | Yetkazuvchidan mahsulot qabul qilish |
| 📤 Chiqim   | Ijara, transport va boshqa xarajatlar |
| 👤 Mijozlar | Qarz nazorati, to'lov tarixi |
| 📊 Statistika | Grafik, foyda, top mahsulotlar |
| 📋 Tarix    | Barcha sotuvlar ro'yxati |

## ⌨️ Tezkor tugmalar
- **Enter** (qidiruv) — barcode orqali mahsulot qo'shish
- **Ikki marta bosish** — tafsilot ko'rish (jadvalda)
