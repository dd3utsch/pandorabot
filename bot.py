import os
import threading
from flask import Flask
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9065067757:AAFHtInLBoQYxF0OtfLfZRwlX_UHcmTBSOI")

FILES = {
    "opt1": ("file1.txt", "فایل اول"),
    "opt2": ("file2.txt", "فایل دوم"),
}

WELCOME_TEXT = "pandora is a box."
ABOUT_TEXT = "pandora is a box."

web_app = Flask(__name__)


@web_app.route("/")
def home():
    return "pandora is a box."


def run_web_server():
    port = int(os.environ.get("PORT", 10000))
    web_app.run(host="0.0.0.0", port=port)


def get_user_stats(context: ContextTypes.DEFAULT_TYPE) -> dict:
    if "downloads_count" not in context.user_data:
        context.user_data["downloads_count"] = 0
    return context.user_data


def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("فایل اول", callback_data="menu_opt1"),
            InlineKeyboardButton("فایل دوم", callback_data="menu_opt2"),
        ],
        [
            InlineKeyboardButton("پروفایل", callback_data="profile"),
            InlineKeyboardButton("درباره جعبه", callback_data="about"),
        ],
    ])


def file_menu_keyboard(option_key: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("دریافت فایل", callback_data=f"download_{option_key}"),
            InlineKeyboardButton("بازگشت", callback_data="back_main"),
        ]
    ])


def back_only_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("بازگشت", callback_data="back_main")]
    ])


def format_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    user = update.effective_user
    stats = get_user_stats(context)
    full_name = user.full_name if user and user.full_name else "نامشخص"
    user_id = user.id if user else 0
    count = stats["downloads_count"]

    return (
        f"نام: {full_name}\n"
        f"آیدی عددی: {user_id}\n"
        f"فایل‌های گرفته‌شده: {count}"
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    get_user_stats(context)
    await update.message.reply_text(
        WELCOME_TEXT,
        reply_markup=main_menu_keyboard(),
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    stats = get_user_stats(context)

    if data in ("menu_opt1", "menu_opt2"):
        key = "opt1" if data == "menu_opt1" else "opt2"
        _, title = FILES[key]
        await query.edit_message_text(
            title,
            reply_markup=file_menu_keyboard(key),
        )

    elif data == "profile":
        await query.edit_message_text(
            format_profile(update, context),
            reply_markup=back_only_keyboard(),
        )

    elif data == "about":
        await query.edit_message_text(
            ABOUT_TEXT,
            reply_markup=back_only_keyboard(),
        )

    elif data == "back_main":
        await query.edit_message_text(
            WELCOME_TEXT,
            reply_markup=main_menu_keyboard(),
        )

    elif data.startswith("download_"):
        key = data.replace("download_", "", 1)
        file_info = FILES.get(key)
        if not file_info:
            await query.edit_message_text(
                "فایل پیدا نشد.",
                reply_markup=back_only_keyboard(),
            )
            return

        file_path, _ = file_info
        if os.path.exists(file_path):
            stats["downloads_count"] += 1
            with open(file_path, "rb") as f:
                await query.message.reply_document(document=f, filename=file_path)
            await query.edit_message_text(
                WELCOME_TEXT,
                reply_markup=main_menu_keyboard(),
            )
        else:
            await query.edit_message_text(
                f"فایل {file_path} پیدا نشد.",
                reply_markup=back_only_keyboard(),
            )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است.")
    threading.Thread(target=run_web_server, daemon=True).start()
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Pandora bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()