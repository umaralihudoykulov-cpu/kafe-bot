from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async

from bot.sozlamalar import ADMIN_TELEGRAM_ID
from bot import django_ormni_ishga_tushur
from bot_tugmalar.asosiy_tugmalar import admin_asosiy_menyu
from bot.holatlar import AdminKategoriyaHolatlari

router = Router()

def adminmi(telegram_id: int) -> bool:
    return telegram_id == ADMIN_TELEGRAM_ID

# ORM setup: eng yaxshisi 1 marta
django_ormni_ishga_tushur()

@router.message(F.text == "➕ Kategoriya qo‘shish")
async def kategoriya_qoshishni_boshlash(message: Message, state: FSMContext) -> None:
    if not adminmi(message.from_user.id):
        await message.answer("Siz admin emassiz.")
        return

    await state.set_state(AdminKategoriyaHolatlari.kategoriya_nomi_kutilmoqda)
    await message.answer("Kategoriya nomini yuboring (masalan: Lavash):")

@router.message(AdminKategoriyaHolatlari.kategoriya_nomi_kutilmoqda)
async def kategoriya_nomini_qabul_qilish(message: Message, state: FSMContext) -> None:
    if not adminmi(message.from_user.id):
        await message.answer("Siz admin emassiz.")
        await state.clear()
        return

    from hisob.models import Kategoriya

    nom = (message.text or "").strip()

    if not nom:
        await message.answer("Nom bo‘sh bo‘lmasin. Qayta yuboring:")
        return
   
    kategoriya, yaratildimi = await sync_to_async(Kategoriya.objects.get_or_create)(nom=nom)

    await state.clear()

    if yaratildimi:
        await message.answer(f"Kategoriya qo‘shildi ✅: {kategoriya.nom}")
    else:
        await message.answer(f"Bu kategoriya avval bor ✅: {kategoriya.nom}")

    await message.answer("Asosiy menyu:", reply_markup=admin_asosiy_menyu())