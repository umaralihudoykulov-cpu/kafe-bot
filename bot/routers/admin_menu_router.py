from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async

from bot import django_ormni_ishga_tushur
from bot.sozlamalar import ADMIN_TELEGRAM_ID
from bot.holatlar import AdminMenuHolatlari
from bot_tugmalar.asosiy_tugmalar import admin_asosiy_menyu
from bot_tugmalar.admin_menu_tugmalar import kategoriya_tanlash_tugmalari

router = Router()

django_ormni_ishga_tushur()

def adminmi(telegram_id: int) -> bool:
    return telegram_id == ADMIN_TELEGRAM_ID

def bekor_tugma() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True,
    )

# =========================
# MENU QO‘SHISH (Admin)
# =========================
@router.message(F.text == "➕ Menu qo‘shish")
async def menu_qoshishni_boshlash(message: Message, state: FSMContext) -> None:
    if not adminmi(message.from_user.id):
        await message.answer("Siz admin emassiz.")
        return

    from hisob.models import Kategoriya

    nomlar = await sync_to_async(list)(Kategoriya.objects.values_list("nom", flat=True))

    if not nomlar:
        await message.answer("Hali kategoriya yo‘q. Avval kategoriya qo‘shing.")
        return

    await state.set_state(AdminMenuHolatlari.kategoriya_tanlash_kutilmoqda)
    await message.answer(
        "Qaysi kategoriya uchun menu qo‘shamiz? (tugmadan tanlang)",
        reply_markup=kategoriya_tanlash_tugmalari(nomlar),
    )

@router.message(AdminMenuHolatlari.kategoriya_tanlash_kutilmoqda)
async def menu_kategoriya_tanlash(message: Message, state: FSMContext) -> None:
    if not adminmi(message.from_user.id):
        await state.clear()
        await message.answer("Siz admin emassiz.")
        return

    tanlov = (message.text or "").strip()

    if tanlov == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=admin_asosiy_menyu())
        return

    from hisob.models import Kategoriya

    kategoriya = await sync_to_async(Kategoriya.objects.filter(nom=tanlov).first)()
    if not kategoriya:
        await message.answer("Bunday kategoriya yo‘q. Tugmadan tanlang.")
        return

    await state.update_data(kategoriya_id=kategoriya.id)
    await state.set_state(AdminMenuHolatlari.menu_nomi_kutilmoqda)  # YANGI
    await message.answer("Menu nomini yuboring (masalan: Coca cola):", reply_markup=bekor_tugma())  # YANGI

@router.message(AdminMenuHolatlari.menu_nomi_kutilmoqda)
async def menu_nomi_qabul_qilish(message: Message, state: FSMContext) -> None:
    if not adminmi(message.from_user.id):
        await state.clear()
        await message.answer("Siz admin emassiz.")
        return

    matn = (message.text or "").strip()

    if matn == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=admin_asosiy_menyu())
        return

    if not matn:
        await message.answer("Menu nomi bo‘sh bo‘lmasin. Qayta yuboring:")
        return

    await state.update_data(menu_nomi=matn)  # YANGI
    await state.set_state(AdminMenuHolatlari.rasm_kutilmoqda)
    await message.answer("Endi rasm yuboring (foto):", reply_markup=bekor_tugma())

@router.message(AdminMenuHolatlari.rasm_kutilmoqda)
async def menu_rasm_qabul_qilish(message: Message, state: FSMContext) -> None:
    if not adminmi(message.from_user.id):
        await state.clear()
        await message.answer("Siz admin emassiz.")
        return

    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=admin_asosiy_menyu())
        return

    if not message.photo:
        await message.answer("Iltimos, foto yuboring.")
        return

    rasm_file_id = message.photo[-1].file_id
    await state.update_data(rasm_file_id=rasm_file_id)

    await state.set_state(AdminMenuHolatlari.narx_kutilmoqda)
    await message.answer("Narxni yuboring (faqat raqam, masalan: 25000):", reply_markup=bekor_tugma())

@router.message(AdminMenuHolatlari.narx_kutilmoqda)
async def menu_narx_qabul_qilish(message: Message, state: FSMContext) -> None:
    if not adminmi(message.from_user.id):
        await state.clear()
        await message.answer("Siz admin emassiz.")
        return

    matn = (message.text or "").strip()

    if matn == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=admin_asosiy_menyu())
        return

    if not matn.isdigit():
        await message.answer("Narx faqat raqam bo‘lsin. Masalan: 25000")
        return

    await state.update_data(narx=int(matn))
    await state.set_state(AdminMenuHolatlari.tafsilot_kutilmoqda)
    await message.answer("Tafsilot yuboring (masalan: katta lavash, sous bilan):", reply_markup=bekor_tugma())

@router.message(AdminMenuHolatlari.tafsilot_kutilmoqda)
async def menu_tafsilot_qabul_qilish(message: Message, state: FSMContext) -> None:
    if not adminmi(message.from_user.id):
        await state.clear()
        await message.answer("Siz admin emassiz.")
        return

    tafsilot = (message.text or "").strip()

    if tafsilot == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=admin_asosiy_menyu())
        return

    from hisob.models import Menu, Kategoriya

    data = await state.get_data()
    kategoriya_id = data["kategoriya_id"]
    menu_nomi = data["menu_nomi"]          # YANGI
    rasm_file_id = data["rasm_file_id"]
    narx = data["narx"]

    kategoriya = await sync_to_async(Kategoriya.objects.get)(id=kategoriya_id)

    await sync_to_async(Menu.objects.create)(
        kategoriya=kategoriya,
        nom=menu_nomi,                      # YANGI
        rasm_file_id=rasm_file_id,
        narx=narx,
        tafsilot=tafsilot,
    )

    await state.clear()
    await message.answer("Menu qo‘shildi ✅", reply_markup=admin_asosiy_menyu())