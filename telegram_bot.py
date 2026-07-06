"""
Telegram bot control panel for the SwiftInk Pinterest bot.

Commands:
  /new              -> generates a fresh pin idea + image, sends it to you
                       as a full-quality image + copyable caption text.
                       You save it and post to Pinterest yourself.
  /new <product>    -> e.g. "/new packaging" to force a topic

This bot never posts anything anywhere — it only generates and sends you
content. Only responds to your own TELEGRAM_CHAT_ID.

Runs a tiny Flask health-check server alongside the bot so it can be
deployed as a free Render Web Service (Background Workers are paid-only).
An external uptime pinger hits the health-check URL every few minutes to
stop Render from putting it to sleep.

Run with: python3 telegram_bot.py
"""

import json
import os
import threading
import uuid

from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, OUTPUT_DIR
from content_generator import generate_pin_idea
from image_generator import build_pin_image

HISTORY_FILE = os.path.join(os.path.dirname(__file__), "post_history.json")
PENDING = {}

# --- tiny web server just so Render treats this as a Web Service ---
flask_app = Flask(__name__)


@flask_app.route("/")
def health_check():
    return "Pinterest bot is alive."


def run_flask():
    port = int(os.environ.get("PORT", 10000))
    flask_app.run(host="0.0.0.0", port=port)


def _load_history() -> list[str]:
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE) as f:
            return json.load(f)
    return []


def _save_history(titles: list[str]):
    with open(HISTORY_FILE, "w") as f:
        json.dump(titles[-50:], f)


def _authorized(update: Update) -> bool:
    return str(update.effective_chat.id) == str(TELEGRAM_CHAT_ID)


async def new_pin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _authorized(update):
        return

    product_hint = " ".join(context.args) if context.args else None
    await update.message.reply_text("Generating a pin idea...")

    history = _load_history()
    idea = generate_pin_idea(product_hint=product_hint, recent_titles=history)

    image_path = build_pin_image(
        title=idea["title"],
        product_photo_path=None,
        out_name=f"{uuid.uuid4().hex[:8]}.png",
    )

    pin_id = uuid.uuid4().hex[:8]
    PENDING[pin_id] = {"idea": idea, "image_path": image_path}

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("👍 Keep it (mark used)", callback_data=f"keep:{pin_id}"),
            InlineKeyboardButton("🔄 Regenerate", callback_data=f"regen:{pin_id}"),
        ]
    ])

    with open(image_path, "rb") as img:
        await update.message.reply_document(
            document=img,
            filename=os.path.basename(image_path),
            caption="Pin image ↑ (full quality, save/download to post manually)",
        )

    copy_text = (
        f"*Title:*\n{idea['title']}\n\n"
        f"*Description:*\n{idea['description']}\n\n"
        f"*Keywords/tags:*\n{', '.join(idea['keywords'])}\n\n"
        f"*Product focus:* {idea['product_focus']}"
    )
    await update.message.reply_text(copy_text, parse_mode="Markdown", reply_markup=keyboard)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not _authorized(update):
        return
    await query.answer()

    action, pin_id = query.data.split(":")
    pending = PENDING.get(pin_id)
    if not pending:
        await query.edit_message_text("This pin idea expired, run /new again.")
        return

    idea, image_path = pending["idea"], pending["image_path"]

    if action == "keep":
        history = _load_history()
        history.append(idea["title"])
        _save_history(history)
        del PENDING[pin_id]
        await query.edit_message_text(
            f"👍 Marked as used: *{idea['title']}*\nGo ahead and upload it to Pinterest manually.",
            parse_mode="Markdown",
        )

    elif action == "regen":
        history = _load_history()
        idea = generate_pin_idea(recent_titles=history)
        image_path = build_pin_image(
            title=idea["title"], product_photo_path=None, out_name=f"{uuid.uuid4().hex[:8]}.png"
        )
        PENDING[pin_id] = {"idea": idea, "image_path": image_path}

        new_keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("👍 Keep it (mark used)", callback_data=f"keep:{pin_id}"),
                InlineKeyboardButton("🔄 Regenerate", callback_data=f"regen:{pin_id}"),
            ]
        ])

        with open(image_path, "rb") as img:
            await query.message.reply_document(
                document=img,
                filename=os.path.basename(image_path),
                caption="Pin image ↑ (full quality, save/download to post manually)",
            )

        copy_text = (
            f"*Title:*\n{idea['title']}\n\n"
            f"*Description:*\n{idea['description']}\n\n"
            f"*Keywords/tags:*\n{', '.join(idea['keywords'])}\n\n"
            f"*Product focus:* {idea['product_focus']}"
        )
        await query.message.reply_text(copy_text, parse_mode="Markdown", reply_markup=new_keyboard)


def main():
    # run the health-check web server in a background thread
    threading.Thread(target=run_flask, daemon=True).start()

    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("new", new_pin))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot running. Send /new in Telegram to generate a pin.")
    app.run_polling()


if __name__ == "__main__":
    main()