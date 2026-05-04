# stats.py  –  Statistika yordamchi funksiyalar
# (database.py dagi statistika() funksiyasini kengaytiradi)

from datetime import date, timedelta
import database as db


def bugungi_stat():
    today = str(date.today())
    return db.statistika(today, today)


def haftalik_stat():
    today = date.today()
    dan = today - timedelta(days=today.weekday())
    return db.statistika(str(dan), str(today))


def oylik_stat():
    today = date.today()
    dan = today.replace(day=1)
    return db.statistika(str(dan), str(today))


def yillik_stat():
    today = date.today()
    dan = today.replace(month=1, day=1)
    return db.statistika(str(dan), str(today))


def oylik_grafik_data(yil=None):
    if yil is None:
        yil = date.today().year
    return db.oylik_statistika(yil)


def kam_mahsulotlar(chegara=10):
    """Omborda oz qolgan mahsulotlar"""
    return [m for m in db.mahsulotlar_royxat() if m["soni"] <= chegara]


def qarzkor_mijozlar():
    """Qarzi bor mijozlar ro'yxati"""
    return [m for m in db.mijozlar_royxat() if m["qarzi"] > 0]


def hisobot_matn(dan, gacha):
    """Matnli hisobot generatsiya qilish"""
    stat = db.statistika(dan, gacha)
    lines = [
        "=" * 50,
        f"    O'YINCHOQ MAGAZIN — HISOBOT",
        f"    {dan}  —  {gacha}",
        "=" * 50,
        f"Sotuv jami:      {stat['sotuv']:>15,.0f} so'm".replace(",", " "),
        f"Tannarx:         {stat['tannarx']:>15,.0f} so'm".replace(",", " "),
        f"Xarajatlar:      {stat['chiqim']:>15,.0f} so'm".replace(",", " "),
        "-" * 50,
        f"SOF FOYDA:       {stat['foyda']:>15,.0f} so'm".replace(",", " "),
        "=" * 50,
        "",
        "ENG KO'P SOTILGAN MAHSULOTLAR:",
        "-" * 50,
    ]
    for i, t in enumerate(stat["top_mahsulotlar"], 1):
        lines.append(
            f"{i:2}. {t['nomi'][:28]:<28} {t['jami_soni']:>5} ta  "
            f"{t['jami_summa']:>12,.0f} so'm".replace(",", " ")
        )
    lines.append("=" * 50)
    return "\n".join(lines)
