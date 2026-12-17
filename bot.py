
import os
import logging
import httpx

from urllib.parse import quote_plus
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👑 أهلاً بك في البوت الملكي!\n\n"
        "🔎 للبحث اكتب:\n"
        "/script اسم اللعبة\n\n"
        "Powered by ScriptBlox.com"
    )


async def script_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args)

    if not query:
        await update.message.reply_text(
            "اكتب اسم اللعبة بعد الأمر.\n"
            "مثال: /script Split or Steal"
        )
        return

    await update.message.reply_text("👑 جاري البحث...")

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(
                "https://scriptblox.com/api/script/search",
                params={"q": query, "max": 10, "page": 1}
            )
            response.raise_for_status()
            data = response.json()

        scripts = data.get("result", {}).get("scripts", [])

        if not scripts:
            await update.message.reply_text("❌ لا توجد نتائج.")
            return

        for i, script in enumerate(scripts, 1):
            title = script.get("title", "بدون اسم")
            game = script.get("game") or {}
            game_name = game.get("name", "غير معروف")

            verified = "موثّق ✅" if script.get("verified") else "غير موثّق"
            key = "يحتاج مفتاح 🔑" if script.get("key") else "بدون مفتاح"

            url = "https://scriptblox.com/?q=" + quote_plus(title)

            keyboard = InlineKeyboardMarkup([[
                InlineKeyboardButton("🔎 عرض النتيجة", url=url)
            ]])

            message = (
                f"👑 النتيجة رقم {i}\n\n"
                f"📜 الاسم: {title}\n"
                f"🎮 اللعبة: {game_name}\n"
                f"🛡 التوثيق: {verified}\n"
                f"🔐 نظام المفتاح: {key}\n\n"
                "Powered by ScriptBlox.com"
            )

            await update.message.reply_text(
                message,
                reply_markup=keyboard
            )

    except Exception:
        logging.exception("Search error")
        await update.message.reply_text(
            "⚠️ حدث خطأ أثناء البحث. حاول لاحقاً."
        )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("script", script_search))

    print("Royal Bot is running!")
    app.run_polling()


if __name__ == "__main__":
    main()
  
