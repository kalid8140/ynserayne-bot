import asyncio
import os
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

CBE_ACCOUNT_NAME = os.getenv("CBE_ACCOUNT_NAME", "")
CBE_ACCOUNT_NUMBER = os.getenv("CBE_ACCOUNT_NUMBER", "")

TELEBIRR_ACCOUNT_NAME = os.getenv("TELEBIRR_ACCOUNT_NAME", "")
TELEBIRR_ACCOUNT_NUMBER = os.getenv("TELEBIRR_ACCOUNT_NUMBER", "")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is missing!")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# PAYMENT BUTTONS
def payment_buttons():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🏦 CBE Payment",
                callback_data="pay_cbe"
            )
        ],
        [
            InlineKeyboardButton(
                text="📱 Telebirr Payment",
                callback_data="pay_telebirr"
            )
        ]
    ])


# ADMIN APPROVAL BUTTONS
def admin_buttons(user_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Approve Payment",
                callback_data=f"approve_{user_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="❌ Reject Payment",
                callback_data=f"reject_{user_id}"
            )
        ]
    ])


# START COMMAND
@dp.message(CommandStart())
async def start(message: Message):

    welcome = (
        "🌍 እንኳን ወደ የንስር ዓይን የሠራተኞች አበል "
        "አስተዳደር አገልግሎታችን በደህና መጡ!\n\n"

        "🌍 Welcome to Yeniserayne Employees Allowance "
        "Management Service!\n\n"

        "Please select your payment method below. ❤️"
    )

    await message.answer(
        welcome,
        reply_markup=payment_buttons()
    )


# CBE PAYMENT
@dp.callback_query(F.data == "pay_cbe")
async def cbe_payment(callback: CallbackQuery):

    if not CBE_ACCOUNT_NAME or not CBE_ACCOUNT_NUMBER:
        await callback.answer(
            "CBE details are not available.",
            show_alert=True
        )
        return

    text = (
        "🏦 CBE PAYMENT\n\n"
        f"Account Name: {CBE_ACCOUNT_NAME}\n"
        f"Account Number: {CBE_ACCOUNT_NUMBER}\n\n"

        "Please make your payment and send a screenshot "
        "of the payment receipt here.\n\n"

        "ክፍያውን ከፈጸሙ በኋላ Screenshot ይላኩ።"
    )

    await callback.message.answer(text)
    await callback.answer()


# TELEBIRR PAYMENT
@dp.callback_query(F.data == "pay_telebirr")
async def telebirr_payment(callback: CallbackQuery):

    if not TELEBIRR_ACCOUNT_NAME or not TELEBIRR_ACCOUNT_NUMBER:
        await callback.answer(
            "Telebirr details are not available.",
            show_alert=True
        )
        return

    text = (
        "📱 TELEBIRR PAYMENT\n\n"
        f"Account Name: {TELEBIRR_ACCOUNT_NAME}\n"
        f"Phone Number: {TELEBIRR_ACCOUNT_NUMBER}\n\n"

        "Please make your payment and send a screenshot "
        "of the payment receipt here.\n\n"

        "ክፍያውን ከፈጸሙ በኋላ Screenshot ይላኩ።"
    )

    await callback.message.answer(text)
    await callback.answer()


# RECEIVE PAYMENT SCREENSHOT
@dp.message(F.photo)
async def receive_payment(message: Message):

    user = message.from_user

    if ADMIN_ID == 0:
        await message.answer("Admin is not configured.")
        return

    caption = (
        "🔔 NEW PAYMENT RECEIPT\n\n"
        f"👤 Name: {user.full_name}\n"
        f"🆔 User ID: {user.id}\n"
        f"📱 Username: @{user.username or 'No username'}\n\n"

        "Please verify the payment."
    )

    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=message.photo[-1].file_id,
        caption=caption,
        reply_markup=admin_buttons(user.id)
    )

    await message.answer(
        "✅ Your payment screenshot has been received.\n"
        "Please wait while the admin verifies your payment.\n\n"

        "ክፍያዎ ተቀብለናል። "
        "እባክዎ ማረጋገጫውን ይጠብቁ።"
    )


# APPROVE PAYMENT
@dp.callback_query(F.data.startswith("approve_"))
async def approve_payment(callback: CallbackQuery):

    if callback.from_user.id != ADMIN_ID:
        await callback.answer(
            "⛔ Admin only!",
            show_alert=True
        )
        return

    user_id = int(callback.data.split("_")[1])

    try:
        await bot.send_message(
            user_id,
            "✅ PAYMENT APPROVED!\n\n"

            "Your payment has been verified successfully.\n"
            "Thank you for using our service! ❤️\n\n"

            "ክፍያዎ ተረጋግጧል። እናመሰግናለን!"
        )

        await callback.message.edit_reply_markup(
            reply_markup=None
        )

        await callback.answer("Payment approved!")

    except Exception as e:
        logging.exception(e)

        await callback.answer(
            "Could not notify the user.",
            show_alert=True
        )


# REJECT PAYMENT
@dp.callback_query(F.data.startswith("reject_"))
async def reject_payment(callback: CallbackQuery):

    if callback.from_user.id != ADMIN_ID:
        await callback.answer(
            "⛔ Admin only!",
            show_alert=True
        )
        return

    user_id = int(callback.data.split("_")[1])

    try:
        await bot.send_message(
            user_id,
            "❌ PAYMENT REJECTED\n\n"

            "Your payment could not be verified. "
            "Please contact the admin.\n\n"

            "ክፍያዎ ማረጋገጥ አልተቻለም።"
        )

        await callback.message.edit_reply_markup(
            reply_markup=None
        )

        await callback.answer("Payment rejected!")

    except Exception as e:
        logging.exception(e)

        await callback.answer(
            "Could not notify the user.",
            show_alert=True
        )


# OTHER MESSAGES
@dp.message()
async def other_messages(message: Message):

    await message.answer(
        "Please select CBE or Telebirr and send your payment screenshot.\n\n"
        "እባክዎ የክፍያ አማራጭ ይምረጡ።"
    )


# RUN BOT
async def main():

    await bot.delete_webhook(drop_pending_updates=True)

    logging.info("Yeniserayne Payment Bot started!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())