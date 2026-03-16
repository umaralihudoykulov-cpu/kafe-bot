from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def kategoriya_tanlash_tugmalari(kategoriya_nomlari: list[str]) -> ReplyKeyboardMarkup:
    qatorlar: list[list[KeyboardButton]] = []

    for nom in kategoriya_nomlari:
        qatorlar.append([KeyboardButton(text=nom)])

    qatorlar.append([KeyboardButton(text="❌ Bekor qilish")])

    return ReplyKeyboardMarkup(keyboard=qatorlar, resize_keyboard=True)