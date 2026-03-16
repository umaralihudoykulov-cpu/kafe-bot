from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async

from bot import django_ormni_ishga_tushur
from bot.sozlamalar import ADMIN_TELEGRAM_ID
from bot.holatlar import UserOrderHolatlari
from bot_tugmalar.inline_tugmalar import admin_order_actions_inline
from hisob.models import Menu, Cart, Order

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
# PDF buyurtma boshlash
# =========================
@router.callback_query(F.data.startswith("order:"))
async def order_boshlash(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    menu_id_str = callback.data.split(":")[1]
    if not menu_id_str.isdigit():
        await callback.message.answer("Xatolik: menu id noto‘g‘ri.")
        return
    menu_id = int(menu_id_str)

    menu = await sync_to_async(Menu.objects.filter(id=menu_id).first)()
    if not menu:
        await callback.message.answer("Bunday menu topilmadi.")
        return

    await state.update_data(menu_id=menu_id)
    await state.set_state(UserOrderHolatlari.chek_pdf_kutilmoqda)
    await callback.message.answer(
        f"Buyurtma: {menu.nom}\nEndi PDF chekni yuboring.",
        reply_markup=bekor_tugma(),
    )


# =========================
# PDF qabul qilish
# =========================
@router.message(UserOrderHolatlari.chek_pdf_kutilmoqda)
async def order_chek_qabul(message: Message, state: FSMContext):
    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.")
        return

    if not message.document or message.document.mime_type != "application/pdf":
        await message.answer("Iltimos, PDF fayl yuboring (PDF bo‘lishi kerak).")
        return

    data = await state.get_data()
    menu_id = data.get("menu_id")
    if not menu_id:
        await state.clear()
        await message.answer("Xatolik: menu topilmadi. Qayta urinib ko‘ring.")
        return

    menu = await sync_to_async(Menu.objects.select_related("kategoriya").get)(id=menu_id)
    user_telegram_id = message.from_user.id
    chek_file_id = message.document.file_id

    order = await sync_to_async(Order.objects.create)(
        foydalanuvchi_telegram_id=user_telegram_id,
        menu=menu,
        chek_file_id=chek_file_id,
        status=Order.STATUS_PENDING,
    )

    await state.clear()
    await message.answer("Chek qabul qilindi ✅ Buyurtma admin ko‘rib chiqadi.")

    caption = (
        f"🧾 Yangi order #{order.id}\n"
        f"User: {user_telegram_id}\n"
        f"Kategoriya: {menu.kategoriya.nom}\n"
        f"Menu: {menu.nom}\n"
        f"Narx: {menu.narx} so‘m\nStatus: pending"
    )

    await message.bot.send_document(
        chat_id=ADMIN_TELEGRAM_ID,
        document=chek_file_id,
        caption=caption,
        reply_markup=admin_order_actions_inline(order.id),
    )


# =========================
# Korzinkaga qo‘shish
# =========================
@router.callback_query(F.data.startswith("cart_add:"))
async def add_to_cart(callback: CallbackQuery):
    await callback.answer()
    menu_id_str = callback.data.split(":")[1]
    if not menu_id_str.isdigit():
        await callback.message.answer("Xatolik: menu id noto‘g‘ri.")
        return
    menu_id = int(menu_id_str)

    menu = await sync_to_async(Menu.objects.filter(id=menu_id).first)()
    if not menu:
        await callback.message.answer("Bunday menu topilmadi.")
        return

    user_id = callback.from_user.id
    cart_item = await sync_to_async(
        Cart.objects.filter(foydalanuvchi_telegram_id=user_id, menu=menu).first
    )()

    if cart_item:
        cart_item.quantity += 1
        await sync_to_async(cart_item.save)()
    else:
        await sync_to_async(Cart.objects.create)(
            foydalanuvchi_telegram_id=user_id,
            menu=menu,
            quantity=1
        )

    await callback.message.answer(f"✅ {menu.nom} korzinkaga qo‘shildi ✅")


# =========================
# Korzinkani ko‘rsatish
# =========================
@router.message(F.text == "🛒 Korzinka")
async def show_cart(message: Message):
    user_id = message.from_user.id
    carts = await sync_to_async(list)(
        Cart.objects.filter(foydalanuvchi_telegram_id=user_id).select_related("menu")
    )

    if not carts:
        await message.answer("🛒 Korzinka bo‘sh")
        return

    text = "🛒 Sizning korzinkangiz:\n\n"
    total = 0
    for item in carts:
        menu = item.menu  # select_related bilan oldin yuklangan
        price = menu.narx * item.quantity
        total += price
        text += f"{menu.nom}\n{item.quantity} x {menu.narx} = {price}\n\n"

    text += f"💰 Jami: {total}"
    await message.answer(text)


# =========================
# Buyurtma berish (manual order)
# =========================
@router.message(F.text == "📦 Buyurtma berish")
async def order_cart(message: Message):
    user_id = message.from_user.id
    carts = await sync_to_async(list)(
        Cart.objects.filter(foydalanuvchi_telegram_id=user_id).select_related("menu")
    )

    if not carts:
        await message.answer("Korzinka bo‘sh, buyurtma berib bo‘lmaydi")
        return

    for item in carts:
        menu = item.menu
        await sync_to_async(Order.objects.create)(
            foydalanuvchi_telegram_id=user_id,
            menu=menu,
            chek_file_id="manual_order",
            status=Order.STATUS_PENDING,
        )

    # Cartni tozalash
    await sync_to_async(Cart.objects.filter(foydalanuvchi_telegram_id=user_id).delete)()
    await message.answer("✅ Buyurtma qabul qilindi")


# =========================
# Bekor qilish tugmasi
# =========================
@router.callback_query(F.data == "bekor_qilish")
async def cancel_action(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer("Bekor qilindi ✅")