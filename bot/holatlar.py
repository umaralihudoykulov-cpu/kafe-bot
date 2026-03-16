from aiogram.fsm.state import StatesGroup, State


class AdminKategoriyaHolatlari(StatesGroup):
    kategoriya_nomi_kutilmoqda = State()


class AdminMenuHolatlari(StatesGroup):
    kategoriya_tanlash_kutilmoqda = State()
    menu_nomi_kutilmoqda = State()
    rasm_kutilmoqda = State()
    narx_kutilmoqda = State()
    tafsilot_kutilmoqda = State()


# =========================
# ✅ UPDATED (8-qadam): USER order holati qo‘shildi
# =========================
class UserOrderHolatlari(StatesGroup):
    chek_pdf_kutilmoqda = State()
