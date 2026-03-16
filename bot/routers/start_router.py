from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from asgiref.sync import sync_to_async

from bot.sozlamalar import ADMIN_TELEGRAM_ID
from bot import django_ormni_ishga_tushur
from bot_tugmalar.asosiy_tugmalar import user_asosiy_menyu, admin_asosiy_menyu

router = Router()

# ----------------------------
# Admin tekshiruvi
# ----------------------------
def adminmi(telegram_id: int) -> bool:
    return telegram_id == ADMIN_TELEGRAM_ID
    # Agar ko'p admin bo'lsa:
    # return telegram_id in [12345678, 87654321]


# ----------------------------
# Django ORM ni ishga tushurish (1 marta)
# ----------------------------
django_ormni_ishga_tushur()


# ----------------------------
# /start handler
# ----------------------------
@router.message(CommandStart())
async def start_buyrugi(message: Message) -> None:
    """
    Foydalanuvchi /start bosganda ro'yxatdan o'tadi
    va tegishli menyu chiqariladi (admin yoki user)
    """
    from hisob.models import Foydalanuvchi

    telegram_id = message.from_user.id
    ism = message.from_user.full_name
    username = message.from_user.username

    # Django ORM async bilan ishlashi uchun sync_to_async
    _, yaratildimi = await sync_to_async(Foydalanuvchi.objects.get_or_create)(
        telegram_id=telegram_id,
        defaults={"ism": ism, "username": username},
    )

    # Xabar matni
    matn = "Ro‘yxatdan o‘tdingiz ✅" if yaratildimi else "Xush kelibsiz ✅"

    # Admin yoki User menyu tanlash
    tugma = admin_asosiy_menyu() if adminmi(telegram_id) else user_asosiy_menyu()

    # Xabar yuborish
    await message.answer(matn)
    await message.answer("Asosiy menyu:", reply_markup=tugma)