import asyncio
import logging
import os


from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

# =========================================================
# НАСТРОЙКИ
# =========================================================

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("BOT_TOKEN не найден")


# ID приватного канала
CHANNEL_ID = -1004416602010

# Стоимость доступа
PRICE = 15

# =========================================================
# ВЛАДЕЛЕЦ №1
# =========================================================

OWNER_1_ID = 8118231668
OWNER_1_USERNAME = "onlydreamerse"

# =========================================================
# ВЛАДЕЛЕЦ №2
# =========================================================

OWNER_2_ID = 6266957853
OWNER_2_USERNAME = "scarletsin67"


# =========================================================
# BOT
# =========================================================

bot = Bot(TOKEN)
dp = Dispatcher()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# =========================================================
# ХРАНЕНИЕ ОПЛАТ
# =========================================================

# user_id: {
#     "owner_id": ID владельца,
#     "owner_username": username владельца,
#     "status": waiting / approved / rejected,
#     "notified": True / False
# }

payments = {}


# =========================================================
# ГЛАВНАЯ КЛАВИАТУРА
# =========================================================

def main_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="👤 @onlydreamerse",
                    url=f"https://t.me/{OWNER_1_USERNAME}"
                ),
                InlineKeyboardButton(
                    text="👤 @scarletsin67",
                    url=f"https://t.me/{OWNER_2_USERNAME}"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"⭐ Получить доступ — {PRICE} ⭐",
                    callback_data="buy_access"
                )
            ]
        ]
    )


# =========================================================
# ВЫБОР ВЛАДЕЛЬЦА
# =========================================================

def owners_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"🐻 Отправить {PRICE} ⭐ @{OWNER_1_USERNAME}",
                    callback_data="owner_1"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"🐻 Отправить {PRICE} ⭐ @{OWNER_2_USERNAME}",
                    callback_data="owner_2"
                )
            ],
            [
                InlineKeyboardButton(
                    text="◀️ Назад",
                    callback_data="back"
                )
            ]
        ]
    )


# =========================================================
# КНОПКА ПОДТВЕРЖДЕНИЯ ВЛАДЕЛЬЦА
# =========================================================

def owner_confirm_keyboard(user_id: int):

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ ПОДТВЕРДИТЬ ОПЛАТУ",
                    callback_data=f"confirm_{user_id}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ ОТКЛОНИТЬ",
                    callback_data=f"reject_{user_id}"
                )
            ]
        ]
    )


# =========================================================
# КНОПКА "Я ОТПРАВИЛ"
# =========================================================

def sent_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"✅ Я отправил {PRICE} ⭐",
                    callback_data="sent_stars"
                )
            ],
            [
                InlineKeyboardButton(
                    text="◀️ Назад",
                    callback_data="buy_access"
                )
            ]
        ]
    )


# =========================================================
# START
# =========================================================

@dp.message(CommandStart())
async def start(message: Message):

    text = (
        "🔴 <b>Доступ «Алый Грех»</b>\n\n"

        "Закрытый канал с доступом по заявке.\n\n"

        f"Для получения доступа необходимо оплатить "
        f"<b>{PRICE} ⭐ Telegram Stars</b>.\n\n"

        "После успешной оплаты владелец, которому "
        "ты отправил подарок, подтвердит оплату.\n\n"

        "После подтверждения бот автоматически выдаст "
        "тебе персональную ссылку для подачи заявки "
        "на вступление.\n\n"

        "👤 <b>Владельцы:</b>"
    )

    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=main_keyboard()
    )


# =========================================================
# НАЖАТИЕ "ПОЛУЧИТЬ ДОСТУП"
# =========================================================

@dp.callback_query(F.data == "buy_access")
async def buy_access(callback: CallbackQuery):

    await callback.answer()

    text = (
        "🐻 <b>Оплата доступа</b>\n\n"

        f"Стоимость: <b>{PRICE} ⭐</b>\n\n"

        "Выбери владельца, которому отправишь подарок.\n\n"

        "После отправки подарка вернись сюда "
        "и нажми <b>«Я отправил 15 ⭐»</b>.\n\n"

        "После этого уведомление получит "
        "<b>только выбранный тобой владелец</b>.\n\n"

        "Он проверит получение подарка и подтвердит оплату."
    )

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=owners_keyboard()
    )


# =========================================================
# ВЫБРАН OWNER 1
# =========================================================

@dp.callback_query(F.data == "owner_1")
async def select_owner_1(callback: CallbackQuery):

    user_id = callback.from_user.id

    payments[user_id] = {
        "owner_id": OWNER_1_ID,
        "owner_username": OWNER_1_USERNAME,
        "status": "waiting",
        "notified": False
    }

    text = (
        "🐻 <b>Получатель выбран</b>\n\n"

        f"Владелец: <b>@{OWNER_1_USERNAME}</b>\n\n"

        f"Отправь ему подарок стоимостью <b>{PRICE} ⭐</b>.\n\n"

        "После отправки обязательно вернись в бот "
        "и нажми кнопку ниже.\n\n"

        "После этого <b>только @"
        f"{OWNER_1_USERNAME}</b> получит уведомление "
        "о твоей оплате."
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"🐻 Открыть @{OWNER_1_USERNAME}",
                    url=f"https://t.me/{OWNER_1_USERNAME}"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"✅ Я отправил {PRICE} ⭐",
                    callback_data="sent_stars"
                )
            ],
            [
                InlineKeyboardButton(
                    text="◀️ Назад",
                    callback_data="buy_access"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=keyboard
    )

    await callback.answer()


# =========================================================
# ВЫБРАН OWNER 2
# =========================================================

@dp.callback_query(F.data == "owner_2")
async def select_owner_2(callback: CallbackQuery):

    user_id = callback.from_user.id

    payments[user_id] = {
        "owner_id": OWNER_2_ID,
        "owner_username": OWNER_2_USERNAME,
        "status": "waiting",
        "notified": False
    }

    text = (
        "🐻 <b>Получатель выбран</b>\n\n"

        f"Владелец: <b>@{OWNER_2_USERNAME}</b>\n\n"

        f"Отправь ему подарок стоимостью <b>{PRICE} ⭐</b>.\n\n"

        "После отправки обязательно вернись в бот "
        "и нажми кнопку ниже.\n\n"

        "После этого <b>только @"
        f"{OWNER_2_USERNAME}</b> получит уведомление "
        "о твоей оплате."
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"🐻 Открыть @{OWNER_2_USERNAME}",
                    url=f"https://t.me/{OWNER_2_USERNAME}"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"✅ Я отправил {PRICE} ⭐",
                    callback_data="sent_stars"
                )
            ],
            [
                InlineKeyboardButton(
                    text="◀️ Назад",
                    callback_data="buy_access"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=keyboard
    )

    await callback.answer()


# =========================================================
# ПОЛЬЗОВАТЕЛЬ НАЖАЛ "Я ОТПРАВИЛ"
# =========================================================

@dp.callback_query(F.data == "sent_stars")
async def sent_stars(callback: CallbackQuery):

    user_id = callback.from_user.id

    # -----------------------------------------------------
    # ПРОВЕРЯЕМ, ЧТО ВЛАДЕЛЕЦ БЫЛ ВЫБРАН
    # -----------------------------------------------------

    if user_id not in payments:

        await callback.answer(
            "Сначала выбери владельца.",
            show_alert=True
        )

        return

    payment = payments[user_id]

    # -----------------------------------------------------
    # УЖЕ ПОДТВЕРЖДЕНО
    # -----------------------------------------------------

    if payment["status"] == "approved":

        await callback.answer(
            "Оплата уже подтверждена.",
            show_alert=True
        )

        return

    # -----------------------------------------------------
    # УЖЕ ОТПРАВЛЕНО ВЛАДЕЛЬЦУ
    # -----------------------------------------------------

    if payment["notified"]:

        await callback.answer(
            "Заявка уже отправлена владельцу.",
            show_alert=True
        )

        return

    owner_id = payment["owner_id"]
    owner_username = payment["owner_username"]

    # -----------------------------------------------------
    # ДАННЫЕ ПОКУПАТЕЛЯ
    # -----------------------------------------------------

    if callback.from_user.username:

        buyer_username = (
            f"@{callback.from_user.username}"
        )

    else:

        buyer_username = (
            callback.from_user.full_name
        )

    # -----------------------------------------------------
    # ПОМЕЧАЕМ ЗАЯВКУ
    # -----------------------------------------------------

    payments[user_id]["notified"] = True

    # -----------------------------------------------------
    # СООБЩЕНИЕ ПОКУПАТЕЛЮ
    # -----------------------------------------------------

    await callback.message.edit_text(
        "⏳ <b>Оплата отправлена на проверку.</b>\n\n"

        f"Получатель: <b>@{owner_username}</b>\n"
        f"Сумма: <b>{PRICE} ⭐</b>\n\n"

        "Уведомление отправлено выбранному владельцу.\n\n"

        "После подтверждения бот автоматически "
        "отправит тебе ссылку на вступление.",
        
        parse_mode="HTML"
    )

    await callback.answer(
        "Уведомление отправлено."
    )

    # =====================================================
    # СООБЩЕНИЕ ТОЛЬКО ВЫБРАННОМУ ВЛАДЕЛЬЦУ
    # =====================================================

    owner_text = (
        "🔔 <b>НОВАЯ ОПЛАТА</b>\n\n"

        "👤 <b>Покупатель:</b>\n"
        f"{buyer_username}\n\n"

        f"🆔 ID: <code>{user_id}</code>\n\n"

        f"⭐ <b>Сумма: {PRICE} Stars</b>\n\n"

        "📌 <b>Получатель:</b>\n"
        f"@{owner_username}\n\n"

        "Проверь свой аккаунт и убедись, "
        "что действительно получил подарок "
        f"на <b>{PRICE} ⭐</b>.\n\n"

        "Если подарок получен — подтверди оплату."
    )

    try:

        await bot.send_message(
            chat_id=owner_id,
            text=owner_text,
            parse_mode="HTML",
            reply_markup=owner_confirm_keyboard(user_id)
        )

    except Exception as e:

        logging.exception(
            "Не удалось отправить сообщение владельцу "
            "%s: %s",
            owner_id,
            e
        )

        payments[user_id]["notified"] = False

        await callback.message.answer(
            "⚠️ <b>Не удалось связаться с выбранным владельцем.</b>\n\n"

            "Убедись, что владелец уже запускал этого бота "
            "через /start.\n\n"

            "Если проблема сохраняется — обратись "
            "к администрации.",
            
            parse_mode="HTML"
        )


# =========================================================
# ПОДТВЕРЖДЕНИЕ ОПЛАТЫ ВЛАДЕЛЬЦЕМ
# =========================================================

@dp.callback_query(F.data.startswith("confirm_"))
async def confirm_payment(callback: CallbackQuery):

    current_owner_id = callback.from_user.id

    # -----------------------------------------------------
    # ПОЛУЧАЕМ ID ПОКУПАТЕЛЯ
    # -----------------------------------------------------

    try:

        buyer_id = int(
            callback.data.split("_")[1]
        )

    except (ValueError, IndexError):

        await callback.answer(
            "Ошибка данных.",
            show_alert=True
        )

        return

    # -----------------------------------------------------
    # ПРОВЕРЯЕМ ЗАЯВКУ
    # -----------------------------------------------------

    if buyer_id not in payments:

        await callback.answer(
            "Заявка не найдена.",
            show_alert=True
        )

        return

    payment = payments[buyer_id]

    # -----------------------------------------------------
    # ГЛАВНАЯ ПРОВЕРКА
    # -----------------------------------------------------
    # Подтвердить может ТОЛЬКО тот владелец,
    # которого выбрал покупатель.
    # -----------------------------------------------------

    if payment["owner_id"] != current_owner_id:

        await callback.answer(
            "⛔ Эта оплата предназначена другому владельцу.",
            show_alert=True
        )

        return

    # -----------------------------------------------------
    # ПРОВЕРКА СТАТУСА
    # -----------------------------------------------------

    if payment["status"] == "approved":

        await callback.answer(
            "Эта оплата уже подтверждена.",
            show_alert=True
        )

        return

    if payment["status"] == "rejected":

        await callback.answer(
            "Эта оплата уже отклонена.",
            show_alert=True
        )

        return

    # =====================================================
    # СОЗДАЁМ ПЕРСОНАЛЬНУЮ ССЫЛКУ
    # =====================================================

    try:

     invite = await bot.create_chat_invite_link(
    chat_id=CHANNEL_ID,
    name=f"Paid access {buyer_id}",
    creates_join_request=True
)

    except Exception as e:

        logging.exception(
            "Ошибка создания invite link: %s",
            e
        )

        await callback.answer(
            "❌ Не удалось создать ссылку.",
            show_alert=True
        )

        await callback.message.answer(
            "⚠️ <b>Не удалось создать ссылку.</b>\n\n"
            f"<code>{str(e)}</code>\n\n"

            "Проверь, что бот является администратором "
            "приватного канала и имеет право приглашать "
            "пользователей.",
            
            parse_mode="HTML"
        )

        return

    # =====================================================
    # МЕНЯЕМ СТАТУС
    # =====================================================

    payments[buyer_id]["status"] = "approved"

    payments[buyer_id]["invite_link"] = (
        invite.invite_link
    )

    # =====================================================
    # ОТПРАВЛЯЕМ ССЫЛКУ ТОЛЬКО ПОКУПАТЕЛЮ
    # =====================================================

    buyer_text = (
        "✅ <b>Оплата подтверждена!</b>\n\n"

        f"⭐ Получено: <b>{PRICE} Stars</b>\n\n"

        "Твоя оплата подтверждена владельцем.\n\n"

        "Теперь ты можешь подать заявку "
        "на вступление в приватный канал.\n\n"

        "🔴 После отправки заявки дождись её одобрения."
    )

    buyer_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔴 ПОДАТЬ ЗАЯВКУ",
                    url=invite.invite_link
                )
            ]
        ]
    )

    try:

        await bot.send_message(
            chat_id=buyer_id,
            text=buyer_text,
            parse_mode="HTML",
            reply_markup=buyer_keyboard
        )

    except Exception as e:

        logging.exception(
            "Не удалось отправить ссылку покупателю "
            "%s: %s",
            buyer_id,
            e
        )

    # =====================================================
    # ОБНОВЛЯЕМ СООБЩЕНИЕ ВЛАДЕЛЬЦА
    # =====================================================

    try:

        await callback.message.edit_text(
            callback.message.text
            + "\n\n"
            "━━━━━━━━━━━━━━━━\n"
            "✅ <b>ОПЛАТА ПОДТВЕРЖДЕНА</b>\n\n"
            "🔗 Персональная ссылка отправлена покупателю.",
            parse_mode="HTML"
        )

    except Exception:
        pass

    await callback.answer(
        "Оплата подтверждена.",
        show_alert=True
    )


# =========================================================
# ОТКЛОНЕНИЕ ОПЛАТЫ
# =========================================================

@dp.callback_query(F.data.startswith("reject_"))
async def reject_payment(callback: CallbackQuery):

    current_owner_id = callback.from_user.id

    # -----------------------------------------------------
    # ID ПОКУПАТЕЛЯ
    # -----------------------------------------------------

    try:

        buyer_id = int(
            callback.data.split("_")[1]
        )

    except (ValueError, IndexError):

        await callback.answer(
            "Ошибка данных.",
            show_alert=True
        )

        return

    # -----------------------------------------------------
    # ПРОВЕРКА
    # -----------------------------------------------------

    if buyer_id not in payments:

        await callback.answer(
            "Заявка не найдена.",
            show_alert=True
        )

        return

    payment = payments[buyer_id]

    # -----------------------------------------------------
    # ТОЛЬКО ВЫБРАННЫЙ ВЛАДЕЛЕЦ
    # -----------------------------------------------------

    if payment["owner_id"] != current_owner_id:

        await callback.answer(
            "⛔ Эта оплата предназначена другому владельцу.",
            show_alert=True
        )

        return

    # -----------------------------------------------------
    # ПРОВЕРКА СТАТУСА
    # -----------------------------------------------------

    if payment["status"] != "waiting":

        await callback.answer(
            "Заявка уже обработана.",
            show_alert=True
        )

        return

    # -----------------------------------------------------
    # ОТКЛОНЯЕМ
    # -----------------------------------------------------

    payments[buyer_id]["status"] = "rejected"

    # =====================================================
    # СООБЩЕНИЕ ПОКУПАТЕЛЮ
    # =====================================================

    try:

        await bot.send_message(
            chat_id=buyer_id,

            text=(
                "❌ <b>Оплата не подтверждена.</b>\n\n"

                f"Владелец не подтвердил получение "
                f"{PRICE} ⭐.\n\n"

                "Если ты действительно отправил подарок, "
                "обратись к администрации."
            ),

            parse_mode="HTML"
        )

    except Exception as e:

        logging.exception(
            "Не удалось уведомить покупателя %s: %s",
            buyer_id,
            e
        )

    # =====================================================
    # ОБНОВЛЯЕМ СООБЩЕНИЕ ВЛАДЕЛЬЦА
    # =====================================================

    try:

        await callback.message.edit_text(
            callback.message.text
            + "\n\n"
            "━━━━━━━━━━━━━━━━\n"
            "❌ <b>ОПЛАТА ОТКЛОНЕНА</b>",
            parse_mode="HTML"
        )

    except Exception:
        pass

    await callback.answer(
        "Оплата отклонена.",
        show_alert=True
    )


# =========================================================
# КОМАНДА /ID
# =========================================================

@dp.message(F.text == "/id")
async def get_id(message: Message):

    await message.answer(
        "🆔 <b>Твой Telegram ID:</b>\n\n"
        f"<code>{message.from_user.id}</code>",
        parse_mode="HTML"
    )


# =========================================================
# ЗАПУСК
# =========================================================

async def main():

    logging.info("Бот запускается...")

    await bot.delete_webhook(
        drop_pending_updates=True
    )

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())