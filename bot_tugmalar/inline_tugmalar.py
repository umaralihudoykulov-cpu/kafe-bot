from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def kategoriyalar_inline(kategoriyalar: list[dict]) -> InlineKeyboardMarkup:
    tugmalar: list[list[InlineKeyboardButton]] = []
    for k in kategoriyalar:
        tugmalar.append([InlineKeyboardButton(text=k["nom"], callback_data=f"kat:{k['id']}")])
    return InlineKeyboardMarkup(inline_keyboard=tugmalar)


def menular_inline(menular: list[dict]) -> InlineKeyboardMarkup:
    tugmalar: list[list[InlineKeyboardButton]] = []
    for m in menular:
        nom = m["nom"][:30]
        tugmalar.append([InlineKeyboardButton(text=f"{nom} — {m['narx']} so‘m", callback_data=f"menu:{m['id']}")])
    tugmalar.append([InlineKeyboardButton(text="⬅️ Kategoriyalar", callback_data="kat_orqaga")])
    return InlineKeyboardMarkup(inline_keyboard=tugmalar)


def menu_detail_order_inline(menu_id: int, kategoriya_id: int) -> InlineKeyboardMarkup:
    """
    Menu detail ostida uchta tugma:
    - 🛒 Korzinkaga qo‘shish
    - 🧾 PDF bilan buyurtma berish
    - ⬅️ Menular
    """
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛒 Korzinkaga qo‘shish", callback_data=f"cart_add:{menu_id}")],
            [InlineKeyboardButton(text="🧾 PDF bilan buyurtma berish", callback_data=f"order:{menu_id}")],
            [InlineKeyboardButton(text="⬅️ Menular", callback_data=f"kat:{kategoriya_id}")],
        ]
    )


def admin_order_actions_inline(order_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"ord_ok:{order_id}"),
                InlineKeyboardButton(text="❌ Rad etish", callback_data=f"ord_no:{order_id}"),
            ]
        ]
    )