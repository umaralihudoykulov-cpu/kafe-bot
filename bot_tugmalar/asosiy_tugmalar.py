from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def user_asosiy_menyu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🍽 Menyu")],
            [KeyboardButton(text="🛒 Korzinka")],
            [KeyboardButton(text="📦 Buyurtma berish")],
        ],
        resize_keyboard=True,
    )


def admin_asosiy_menyu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🍽 Menyu")],
            [KeyboardButton(text="➕ Kategoriya qo‘shish")],
            [KeyboardButton(text="➕ Menu qo‘shish")],
        ],
        resize_keyboard=True,
    )