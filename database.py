import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "pos_data.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS mahsulotlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nomi TEXT NOT NULL,
            barcode TEXT UNIQUE,
            narxi REAL NOT NULL DEFAULT 0,
            sotish_narxi REAL NOT NULL DEFAULT 0,
            soni INTEGER NOT NULL DEFAULT 0,
            kategoriya TEXT DEFAULT 'Umumiy',
            yaratilgan TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS mijozlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ism TEXT NOT NULL,
            telefon TEXT,
            manzil TEXT,
            qarzi REAL DEFAULT 0,
            yaratilgan TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS kirimlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mahsulot_id INTEGER REFERENCES mahsulotlar(id),
            soni INTEGER NOT NULL,
            narxi REAL NOT NULL,
            yetkazuvchi TEXT,
            sana TEXT DEFAULT (datetime('now','localtime')),
            izoh TEXT
        );

        CREATE TABLE IF NOT EXISTS sotuvlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mijoz_id INTEGER REFERENCES mijozlar(id),
            jami REAL NOT NULL DEFAULT 0,
            tolov_turi TEXT DEFAULT 'Naqd',
            qarz REAL DEFAULT 0,
            sana TEXT DEFAULT (datetime('now','localtime')),
            izoh TEXT
        );

        CREATE TABLE IF NOT EXISTS sotuv_tafsilot (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sotuv_id INTEGER REFERENCES sotuvlar(id) ON DELETE CASCADE,
            mahsulot_id INTEGER REFERENCES mahsulotlar(id),
            soni INTEGER NOT NULL,
            narxi REAL NOT NULL,
            jami REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS chiqimlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nomi TEXT NOT NULL,
            summa REAL NOT NULL,
            kategoriya TEXT DEFAULT 'Boshqa',
            sana TEXT DEFAULT (datetime('now','localtime')),
            izoh TEXT
        );

        CREATE TABLE IF NOT EXISTS tolovlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mijoz_id INTEGER REFERENCES mijozlar(id),
            summa REAL NOT NULL,
            sana TEXT DEFAULT (datetime('now','localtime')),
            izoh TEXT
        );
    """)

    conn.commit()
    conn.close()


# ─── MAHSULOTLAR ─────────────────────────────────────────────────────────────

def mahsulot_qosh(nomi, barcode, narxi, sotish_narxi, soni, kategoriya="Umumiy"):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO mahsulotlar (nomi, barcode, narxi, sotish_narxi, soni, kategoriya) VALUES (?,?,?,?,?,?)",
            (nomi, barcode or None, narxi, sotish_narxi, soni, kategoriya)
        )
        conn.commit()
        return True, "Mahsulot muvaffaqiyatli qo'shildi"
    except sqlite3.IntegrityError:
        return False, "Bu barcode allaqachon mavjud!"
    finally:
        conn.close()


def mahsulotlar_royxat():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM mahsulotlar ORDER BY nomi").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def mahsulot_tahrir(id, nomi, barcode, narxi, sotish_narxi, soni, kategoriya):
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE mahsulotlar SET nomi=?, barcode=?, narxi=?, sotish_narxi=?, soni=?, kategoriya=? WHERE id=?",
            (nomi, barcode or None, narxi, sotish_narxi, soni, kategoriya, id)
        )
        conn.commit()
        return True, "Mahsulot yangilandi"
    except sqlite3.IntegrityError:
        return False, "Bu barcode allaqachon mavjud!"
    finally:
        conn.close()


def mahsulot_ochir(id):
    conn = get_connection()
    conn.execute("DELETE FROM mahsulotlar WHERE id=?", (id,))
    conn.commit()
    conn.close()


def barcode_qidir(barcode):
    conn = get_connection()
    row = conn.execute("SELECT * FROM mahsulotlar WHERE barcode=?", (barcode,)).fetchone()
    conn.close()
    return dict(row) if row else None


def mahsulot_qidir(qidiruv):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM mahsulotlar WHERE nomi LIKE ? OR barcode LIKE ? ORDER BY nomi",
        (f"%{qidiruv}%", f"%{qidiruv}%")
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── KIRIMLAR ────────────────────────────────────────────────────────────────

def kirim_qosh(mahsulot_id, soni, narxi, yetkazuvchi="", izoh=""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO kirimlar (mahsulot_id, soni, narxi, yetkazuvchi, izoh) VALUES (?,?,?,?,?)",
        (mahsulot_id, soni, narxi, yetkazuvchi, izoh)
    )
    conn.execute("UPDATE mahsulotlar SET soni = soni + ? WHERE id=?", (soni, mahsulot_id))
    conn.commit()
    conn.close()


def kirimlar_royxat(dan=None, gacha=None):
    conn = get_connection()
    query = """
        SELECT k.*, m.nomi as mahsulot_nomi 
        FROM kirimlar k LEFT JOIN mahsulotlar m ON k.mahsulot_id=m.id
    """
    params = []
    if dan and gacha:
        query += " WHERE k.sana BETWEEN ? AND ?"
        params = [dan, gacha + " 23:59:59"]
    query += " ORDER BY k.sana DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── MIJOZLAR ────────────────────────────────────────────────────────────────

def mijoz_qosh(ism, telefon="", manzil=""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO mijozlar (ism, telefon, manzil) VALUES (?,?,?)",
        (ism, telefon, manzil)
    )
    conn.commit()
    conn.close()


def mijozlar_royxat():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM mijozlar ORDER BY ism").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def mijoz_tahrir(id, ism, telefon, manzil):
    conn = get_connection()
    conn.execute(
        "UPDATE mijozlar SET ism=?, telefon=?, manzil=? WHERE id=?",
        (ism, telefon, manzil, id)
    )
    conn.commit()
    conn.close()


def mijoz_tolov(mijoz_id, summa, izoh=""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO tolovlar (mijoz_id, summa, izoh) VALUES (?,?,?)",
        (mijoz_id, summa, izoh)
    )
    conn.execute("UPDATE mijozlar SET qarzi = MAX(0, qarzi - ?) WHERE id=?", (summa, mijoz_id))
    conn.commit()
    conn.close()


def mijoz_tolovlar(mijoz_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM tolovlar WHERE mijoz_id=? ORDER BY sana DESC",
        (mijoz_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── SOTUVLAR ────────────────────────────────────────────────────────────────

def sotuv_saqlash(savat, mijoz_id=None, tolov_turi="Naqd", qarz=0, izoh=""):
    """savat = [{'mahsulot_id':..,'soni':..,'narxi':..,'jami':..}, ...]"""
    conn = get_connection()
    jami = sum(i["jami"] for i in savat)
    cur = conn.execute(
        "INSERT INTO sotuvlar (mijoz_id, jami, tolov_turi, qarz, izoh) VALUES (?,?,?,?,?)",
        (mijoz_id, jami, tolov_turi, qarz, izoh)
    )
    sotuv_id = cur.lastrowid
    for item in savat:
        conn.execute(
            "INSERT INTO sotuv_tafsilot (sotuv_id, mahsulot_id, soni, narxi, jami) VALUES (?,?,?,?,?)",
            (sotuv_id, item["mahsulot_id"], item["soni"], item["narxi"], item["jami"])
        )
        conn.execute(
            "UPDATE mahsulotlar SET soni = soni - ? WHERE id=?",
            (item["soni"], item["mahsulot_id"])
        )
    if qarz > 0 and mijoz_id:
        conn.execute("UPDATE mijozlar SET qarzi = qarzi + ? WHERE id=?", (qarz, mijoz_id))
    conn.commit()
    conn.close()
    return sotuv_id


def sotuvlar_royxat(dan=None, gacha=None):
    conn = get_connection()
    query = """
        SELECT s.*, m.ism as mijoz_nomi
        FROM sotuvlar s LEFT JOIN mijozlar m ON s.mijoz_id=m.id
    """
    params = []
    if dan and gacha:
        query += " WHERE s.sana BETWEEN ? AND ?"
        params = [dan, gacha + " 23:59:59"]
    query += " ORDER BY s.sana DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def sotuv_tafsilot(sotuv_id):
    conn = get_connection()
    rows = conn.execute("""
        SELECT st.*, m.nomi as mahsulot_nomi
        FROM sotuv_tafsilot st LEFT JOIN mahsulotlar m ON st.mahsulot_id=m.id
        WHERE st.sotuv_id=?
    """, (sotuv_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── CHIQIMLAR ───────────────────────────────────────────────────────────────

def chiqim_qosh(nomi, summa, kategoriya="Boshqa", izoh=""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO chiqimlar (nomi, summa, kategoriya, izoh) VALUES (?,?,?,?)",
        (nomi, summa, kategoriya, izoh)
    )
    conn.commit()
    conn.close()


def chiqimlar_royxat(dan=None, gacha=None):
    conn = get_connection()
    query = "SELECT * FROM chiqimlar"
    params = []
    if dan and gacha:
        query += " WHERE sana BETWEEN ? AND ?"
        params = [dan, gacha + " 23:59:59"]
    query += " ORDER BY sana DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── STATISTIKA ──────────────────────────────────────────────────────────────

def statistika(dan, gacha):
    conn = get_connection()
    gacha_full = gacha + " 23:59:59"

    sotuv_jami = conn.execute(
        "SELECT COALESCE(SUM(jami),0) FROM sotuvlar WHERE sana BETWEEN ? AND ?",
        (dan, gacha_full)
    ).fetchone()[0]

    chiqim_jami = conn.execute(
        "SELECT COALESCE(SUM(summa),0) FROM chiqimlar WHERE sana BETWEEN ? AND ?",
        (dan, gacha_full)
    ).fetchone()[0]

    kirim_xarajat = conn.execute(
        "SELECT COALESCE(SUM(soni*narxi),0) FROM kirimlar WHERE sana BETWEEN ? AND ?",
        (dan, gacha_full)
    ).fetchone()[0]

    # Eng ko'p sotilgan
    top_mahsulotlar = conn.execute("""
        SELECT m.nomi, SUM(st.soni) as jami_soni, SUM(st.jami) as jami_summa
        FROM sotuv_tafsilot st
        JOIN sotuvlar s ON st.sotuv_id=s.id
        JOIN mahsulotlar m ON st.mahsulot_id=m.id
        WHERE s.sana BETWEEN ? AND ?
        GROUP BY st.mahsulot_id ORDER BY jami_soni DESC LIMIT 10
    """, (dan, gacha_full)).fetchall()

    # Kunlik savdo (grafik uchun)
    kunlik = conn.execute("""
        SELECT DATE(sana) as kun, COALESCE(SUM(jami),0) as summa
        FROM sotuvlar WHERE sana BETWEEN ? AND ?
        GROUP BY DATE(sana) ORDER BY kun
    """, (dan, gacha_full)).fetchall()

    conn.close()

    # Foyda = sotuv - (sotilgan mahsulotlar tannarxi) - chiqimlar
    # Tannarx hisoblash
    conn2 = get_connection()
    tannarx = conn2.execute("""
        SELECT COALESCE(SUM(st.soni * m.narxi), 0)
        FROM sotuv_tafsilot st
        JOIN sotuvlar s ON st.sotuv_id=s.id
        JOIN mahsulotlar m ON st.mahsulot_id=m.id
        WHERE s.sana BETWEEN ? AND ?
    """, (dan, gacha_full)).fetchone()[0]
    conn2.close()

    foyda = sotuv_jami - tannarx - chiqim_jami

    return {
        "sotuv": sotuv_jami,
        "chiqim": chiqim_jami,
        "kirim_xarajat": kirim_xarajat,
        "tannarx": tannarx,
        "foyda": foyda,
        "top_mahsulotlar": [dict(r) for r in top_mahsulotlar],
        "kunlik": [dict(r) for r in kunlik],
    }


def oylik_statistika(yil):
    conn = get_connection()
    rows = conn.execute("""
        SELECT strftime('%m', sana) as oy, COALESCE(SUM(jami),0) as summa
        FROM sotuvlar WHERE strftime('%Y', sana)=?
        GROUP BY oy ORDER BY oy
    """, (str(yil),)).fetchall()
    conn.close()
    return [dict(r) for r in rows]
