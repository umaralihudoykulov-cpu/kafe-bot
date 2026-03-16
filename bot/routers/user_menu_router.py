from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from asgiref.sync import sync_to_async

from bot import django_ormni_ishga_tushur
from bot_tugmalar.inline_tugmalar import (
    kategoriyalar_inline,
    menular_inline,
    menu_detail_order_inline,
)

from hisob.models import Menu, Cart

router = Router()
django_ormni_ishga_tushur()


# =========================
# USER: 🍽 Menyu -> Kategoriyalar
# =========================
@router.message(F.text == "🍽 Menyu")
async def user_menyu_kategoriyalar(message: Message) -> None:
    from hisob.models import Kategoriya

    kategoriyalar = await sync_to_async(list)(
        Kategoriya.objects.values("id", "nom").order_by("nom")
    )

    if not kategoriyalar:
        await message.answer("Hali kategoriya yo‘q.")
        return

    await message.answer(
        "Kategoriyani tanlang:",
        reply_markup=kategoriyalar_inline(kategoriyalar),
    )


# =========================
# USER: Kategoriya bosildi -> Menular
# =========================
@router.callback_query(F.data.startswith("kat:"))
async def user_kategoriya_menular(callback: CallbackQuery) -> None:
    await callback.answer()

    kategoriya_id_str = callback.data.split(":")[1]
    if not kategoriya_id_str.isdigit():
        await callback.message.answer("Xatolik: kategoriya id noto‘g‘ri.")
        return

    kategoriya_id = int(kategoriya_id_str)

    from hisob.models import Kategoriya, Menu

    kategoriya = await sync_to_async(
        Kategoriya.objects.filter(id=kategoriya_id).first
    )()
    if not kategoriya:
        await callback.message.answer("Bunday kategoriya topilmadi.")
        return

    menular = await sync_to_async(list)(
        Menu.objects.filter(kategoriya_id=kategoriya_id)
        .values("id", "nom", "narx")
        .order_by("-id")
    )

    if not menular:
        await callback.message.answer(
            f"Kategoriya: {kategoriya.nom}\nHali menu yo‘q."
        )
        return

    await callback.message.answer(
        f"Kategoriya: {kategoriya.nom}\nMenulardan birini tanlang:",
        reply_markup=menular_inline(menular),
    )


# =========================
# USER: Orqaga -> Kategoriyalar
# =========================
@router.callback_query(F.data == "kat_orqaga")
async def user_orqaga_kategoriyalar(callback: CallbackQuery) -> None:
    await callback.answer()

    from hisob.models import Kategoriya

    kategoriyalar = await sync_to_async(list)(
        Kategoriya.objects.values("id", "nom").order_by("nom")
    )

    if not kategoriyalar:
        await callback.message.answer("Hali kategoriya yo‘q.")
        return

    await callback.message.answer(
        "Kategoriyani tanlang:",
        reply_markup=kategoriyalar_inline(kategoriyalar),
    )


# =========================
# USER: Menu bosildi -> Detail (foto + narx + tafsilot + Cart tugma)
# =========================
@router.callback_query(F.data.startswith("menu:"))
async def user_menu_detail(callback: CallbackQuery) -> None:
    await callback.answer()

    menu_id_str = callback.data.split(":")[1]
    if not menu_id_str.isdigit():
        await callback.message.answer("Xatolik: menu id noto‘g‘ri.")
        return

    menu_id = int(menu_id_str)

    menu = await sync_to_async(
        Menu.objects.select_related("kategoriya").filter(id=menu_id).first
    )()

    if not menu:
        await callback.message.answer("Bunday menu topilmadi.")
        return

    caption = (
        f"📂 Kategoriya: {menu.kategoriya.nom}\n"
        f"🍽 Menu: {menu.nom}\n"
        f"💰 Narx: {menu.narx} so‘m\n\n"
        f"📝 Tafsilot: {menu.tafsilot or '-'}"
    )

    # Agar rasm bo‘lsa
    if menu.rasm_file_id:
        await callback.message.answer_photo(
            photo=menu.rasm_file_id,
            caption=caption,
            reply_markup=menu_detail_order_inline(menu.id, menu.kategoriya.id),
        )
    else:
        await callback.message.answer(
            caption,
            reply_markup=menu_detail_order_inline(menu.id, menu.kategoriya.id),
        )


# =========================
# USER: 🛒 Cart ga qo‘shish (inline tugma orqali)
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