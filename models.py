# models.py  –  Ma'lumotlar modellari va yordamchi funksiyalar

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class SavatItem:
    mahsulot_id: int
    nomi: str
    soni: int
    narxi: float

    @property
    def jami(self):
        return self.soni * self.narxi


@dataclass
class Savat:
    items: List[SavatItem] = field(default_factory=list)

    def qosh(self, item: SavatItem):
        for ex in self.items:
            if ex.mahsulot_id == item.mahsulot_id:
                ex.soni += item.soni
                return
        self.items.append(item)

    def ochir(self, mahsulot_id: int):
        self.items = [i for i in self.items if i.mahsulot_id != mahsulot_id]

    def tozala(self):
        self.items.clear()

    @property
    def jami(self):
        return sum(i.jami for i in self.items)

    @property
    def bosh(self):
        return len(self.items) == 0

    def dict_list(self):
        return [
            {"mahsulot_id": i.mahsulot_id, "soni": i.soni,
             "narxi": i.narxi, "jami": i.jami}
            for i in self.items
        ]


def format_sum(summa: float) -> str:
    """1234567.5  →  '1 234 567,50 so\'m'"""
    try:
        return f"{summa:,.0f} so'm".replace(",", " ")
    except Exception:
        return str(summa)


KATEGORIYALAR = [
    "Umumiy", "Qo'g'irchoq", "Mashina o'yinchoq", "Qurilish o'yinchoq",
    "Elektronik o'yinchoq", "Sport o'yinchoq", "Ilmiy o'yinchoq", "Boshqa"
]

CHIQIM_KATEGORIYALAR = [
    "Ijara", "Transport", "Elektr", "Suv", "Internet",
    "Ish haqi", "Reklama", "Boshqa"
]

TOLOV_TURLARI = ["Naqd", "Plastik karta", "Qarz", "Aralash"]
