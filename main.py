import asyncio
import os
import logging
import html

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)

# ==============================
# LOGGING
# ==============================

logging.basicConfig(level=logging.INFO)

# ==============================
# ENVIRONMENT VARIABLES
# ==============================

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

CBE_ACCOUNT_NAME = os.getenv("CBE_ACCOUNT_NAME", "")
CBE_ACCOUNT_NUMBER = os.getenv("CBE_ACCOUNT_NUMBER", "")

TELEBIRR_ACCOUNT_NAME = os.getenv("TELEBIRR_ACCOUNT_NAME", "")
TELEBIRR_ACCOUNT_NUMBER = os.getenv("TELEBIRR_ACCOUNT_NUMBER", "")

BSC_WALLET = os.getenv("BSC_BEP20_WALLET_ADDRESS", "")
TRON_WALLET = os.getenv("TRON_TRC20_WALLET_ADDRESS", "")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is missing!")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Temporary payment tracking
user_payments = {}
processed_payments = set()


# ==============================
# PAYMENT BUTTONS
# ==============================

def payment_buttons():

    return InlineKeyboardMarkup(
        inline_keyboard=[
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
            ],
            [
                InlineKeyboardButton(
                    text="🟡 BSC (BEP20)",
                    callback_data="pay_bsc"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔴 TRON (TRC20)",
                    callback_data="pay_tron"
                )
            ]
        ]
    )


# ==============================
# ADMIN APPROVAL BUTTONS
# ==============================

def admin_buttons(user_id):

    return InlineKeyboardMarkup(
        inline_keyboard=[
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
        ]
    )


# ==============================
# PAYMENT DETAILS DISPLAY
# ==============================

async def show_payment(callback, method, title, details):

    user_id = callback.from_user.id

    if not details:
        await callback.answer(
            f"{title} details are not configured.",
            show_alert=True
        )
        return

    user_payments[user_id] = method

    text = (
        f"<b>{title}</b>\n\n"
        f"{details}\n\n"
        "📋 <b>COPY PAYMENT DETAILS</b>\n"
        "Tap the account number or wallet address to copy it.\n\n"
        "After completing your payment, send a screenshot "
        "of your payment receipt here.\n\n"
        "ክፍያውን ከፈጸሙ በኋላ Screenshot ይላኩ።"
    )

    await callback.message.answer(
        text,
        parse_mode="HTML"
    )

    await callback.answer()


# ==============================
# START COMMAND
# ==============================

@dp.message(CommandStart())
async def start(message: Message):

    user_payments.pop(message.from_user.id, None)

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


# ==============================
# CBE PAYMENT
# ==============================

@dp.callback_query(F.data == "pay_cbe")
async def cbe_payment(callback: CallbackQuery):

    details = (
        f"Account Name: <b>{html.escape(CBE_ACCOUNT_NAME)}</b>\n\n"
        f"Account Number:\n"
        f"<code>{html.escape(CBE_ACCOUNT_NUMBER)}</code>"
        if CBE_ACCOUNT_NAME and CBE_ACCOUNT_NUMBER else ""
    )

    await show_payment(
        callback,
        "CBE",
        "🏦 CBE PAYMENT",
        details
    )


# ==============================
# TELEBIRR PAYMENT
# ==============================

@dp.callback_query(F.data == "pay_telebirr")
async def telebirr_payment(callback: CallbackQuery):

    details = (
        f"Account Name: <b>{html.escape(TELEBIRR_ACCOUNT_NAME)}</b>\n\n"
        f"Phone Number:\n"
        f"<code>{html.escape(TELEBIRR_ACCOUNT_NUMBER)}</code>"
        if TELEBIRR_ACCOUNT_NAME and TELEBIRR_ACCOUNT_NUMBER else ""
    )

    await show_payment(
        callback,
        "Telebirr",
        "📱 TELEBIRR PAYMENT",
        details
    )


# ==============================
# BSC BEP20 PAYMENT
# ==============================

@dp.callback_query(F.data == "pay_bsc")
async def bsc_payment(callback: CallbackQuery):

    details = (
        "Network: <b>BNB Smart Chain (BEP20)</b>\n\n"
        "Wallet Address:\n"
        f"<code>{html.escape(BSC_WALLET)}</code>"
        if BSC_WALLET else ""
    )

    await show_payment(
        callback,
        "BSC (BEP20)",
        "🟡 BSC BEP20 PAYMENT",
        details
    )


# ==============================
# TRON TRC20 PAYMENT
# ==============================

@dp.callback_query(F.data == "pay_tron")
async def tron_payment(callback: CallbackQuery):

    details = (
        "Network: <b>TRON (TRC20)</b>\n\n"
        "Wallet Address:\n"
        f"<code>{html.escape(TRON_WALLET)}</code>"
        if TRON_WALLET else ""
    )

    await show_payment(
        callback,
        "TRON (TRC20)",
        "🔴 TRON TRC20 PAYMENT",
        details
    )


# ==============================
# RECEIVE PAYMENT SCREENSHOT
# ==============================

@dp.message(F.photo)
async def receive_payment(message: Message):

    user = message.from_user
    user_id = user.id

    if user_id not in user_payments:

        await message.answer(
            "Please select a payment method first.\n\n"
            "እባክዎ መጀመሪያ የክፍያ ዘዴ ይምረጡ።",
            reply_markup=payment_buttons()
        )
        return

    if ADMIN_ID == 0:

        await message.answer(
            "Admin is not configured."
        )
        return

    method = user_payments[user_id]

    caption = (
        "🔔 NEW PAYMENT RECEIPT\n\n"
        f"👤 Name: {user.full_name}\n"
        f"🆔 User ID: {user_id}\n"
        f"📱 Username: @{user.username or 'No username'}\n"
        f"💳 Payment Method: {method}\n\n"
        "Please verify the payment."
    )

    try:

        await bot.send_photo(
            chat_id=ADMIN_ID,
            photo=message.photo[-1].file_id,
            caption=caption,
            reply_markup=admin_buttons(user_id)
        )

        await message.answer(
            "✅ Your payment screenshot has been received.\n\n"
            "Please wait while the admin verifies your payment.\n\n"
            "ክፍያዎ ተቀብለናል። "
            "እባክዎ ማረጋገጫውን ይጠብቁ።"
        )

    except Exception:

        logging.exception("Failed to send receipt to admin")

        await message.answer(
            "Sorry, your receipt could not be submitted. "
            "Please try again later."
        )


# ==============================
# APPROVE PAYMENT
# ==============================

@dp.callback_query(F.data.startswith("approve_"))
async def approve_payment(callback: CallbackQuery):

    if callback.from_user.id != ADMIN_ID:

        await callback.answer(
            "⛔ Admin only!",
            show_alert=True
        )
        return

    user_id = int(callback.data.split("_")[1])

    if user_id in processed_payments:

        await callback.answer(
            "This payment has already been processed.",
            show_alert=True
        )
        return

    try:

        await bot.send_message(
            user_id,
            "✅ PAYMENT APPROVED!\n\n"
            "Your payment has been verified successfully.\n"
            "Thank you for using our service! ❤️\n\n"
            "ክፍያዎ ተረጋግጧል። እናመሰግናለን!"
        )

        processed_payments.add(user_id)

        await callback.message.edit_reply_markup(
            reply_markup=None
        )

        await callback.answer(
            "Payment approved!"
        )

    except Exception:

        logging.exception("Approval failed")

        await callback.answer(
            "Could not notify the user.",
            show_alert=True
        )


# ==============================
# REJECT PAYMENT
# ==============================

@dp.callback_query(F.data.startswith("reject_"))
async def reject_payment(callback: CallbackQuery):

    if callback.from_user.id != ADMIN_ID:

        await callback.answer(
            "⛔ Admin only!",
            show_alert=True
        )
        return

    user_id = int(callback.data.split("_")[1])

    if user_id in processed_payments:

        await callback.answer(
            "This payment has already been processed.",
            show_alert=True
        )
        return

    try:

        await bot.send_message(
            user_id,
            "❌ PAYMENT REJECTED\n\n"
            "Your payment could not be verified. "
            "Please contact the admin.\n\n"
            "ክፍያዎ ማረጋገጥ አልተቻለም።"
        )

        processed_payments.add(user_id)

        await callback.message.edit_reply_markup(
            reply_markup=None
        )

        await callback.answer(
            "Payment rejected!"
        )

    except Exception:

        logging.exception("Rejection failed")

        await callback.answer(
            "Could not notify the user.",
            show_alert=True
        )


# ==============================
# OTHER MESSAGES
# ==============================

@dp.message()
async def other_messages(message: Message):

    await message.answer(
        "Please select a payment method below.\n\n"
        "እባክዎ የክፍያ ዘዴ ይምረጡ።",
        reply_markup=payment_buttons()
    )


# ==============================
# RUN BOT
# ==============================

async def main():

    await bot.delete_webhook(drop_pending_updates=True)

    logging.info(
        "Yeniserayne Employees Allowance Bot started!"
    )

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())