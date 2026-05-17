import os
import subprocess
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

load_dotenv("/home/mizan/job-alert-bot/.env")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ALLOWED_CHAT_ID = int(os.getenv("TELEGRAM_CHAT_ID"))

async def jobs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != ALLOWED_CHAT_ID:
        await update.message.reply_text("Unauthorized.")
        return

    await update.message.reply_text("Searching verified IT job links now...")

    result = subprocess.run(
        ["/home/mizan/job-alert-bot/venv/bin/python", "/home/mizan/job-alert-bot/job_search.py"],
        capture_output=True,
        text=True,
        timeout=120
    )

    if result.returncode != 0:
        await update.message.reply_text(f"Job search failed:\n{result.stderr[:3000]}")
    else:
        await update.message.reply_text("Job search completed. Check the Telegram report above.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send /jobs to get verified IT job links.")

def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("jobs", jobs))
    app.run_polling()

if __name__ == "__main__":
    main()
