import os
import asyncio
import urllib.parse
import urllib.request
from io import BytesIO

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Selamat datang ke Telegram AI Bot!\n\n"
        "Pilih fungsi:\n\n"
        "/image - Jana gambar AI\n"
        "/edit - Edit gambar AI\n"
        "/video - Video AI\n"
        "/voice - Suara Melayu\n\n"
        "Taip /help untuk panduan."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📌 PANDUAN BOT\n\n"
        "/image diikuti arahan gambar\n"
        "Contoh: /image wanita Melayu memakai baju kurung\n\n"
        "/edit - Fungsi edit gambar\n"
        "/video - Fungsi video AI\n"
        "/voice - Fungsi suara Melayu"
    )


async def image_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = " ".join(context.args)

    if not prompt:
        await update.message.reply_text(
            "🖼️ Masukkan arahan gambar.\n"
            "Contoh: /image seekor kucing comel"
        )
        return

    msg = await update.message.reply_text(
        "🎨 Sedang menghasilkan gambar AI. Sila tunggu..."
    )

    try:
        encoded = urllib.parse.quote(prompt)
        url = (
            f"https://image.pollinations.ai/prompt/{encoded}"
            "?width=768&height=768&nologo=true"
        )

        def download_image():
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Telegram-AI-Bot"}
            )
            with urllib.request.urlopen(req, timeout=180) as response:
                return response.read(), response.headers.get("Content-Type", "")

        data, content_type = await asyncio.to_thread(download_image)

        if not content_type.startswith("image/"):
            raise ValueError("Penyedia tidak memulangkan fail gambar.")

        await update.message.reply_photo(
            photo=BytesIO(data),
            caption="✅ Gambar AI anda sudah siap!"
        )
        await msg.delete()

    except Exception as e:
        print("IMAGE ERROR:", str(e))
        await msg.edit_text(
            "❌ Gambar gagal dijana atau had percuma telah dicapai. "
            "Sila cuba lagi kemudian."
        )


async def edit_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎨 Fungsi edit gambar dipilih.\n"
        "Sambungan penyedia AI edit gambar belum ditetapkan."
    )


async def video_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎬 Fungsi video AI dipilih.\n"
        "Sambungan penyedia video percuma belum ditetapkan."
    )


async def voice_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎙️ Fungsi suara Melayu dipilih.\n"
        "Sambungan suara AI akan ditetapkan dalam langkah seterusnya."
    )


def main():
    port = int(os.environ.get("PORT", 10000))
    render_url = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")
    webhook_secret = os.environ.get("WEBHOOK_SECRET")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("image", image_command))
    app.add_handler(CommandHandler("edit", edit_command))
    app.add_handler(CommandHandler("video", video_command))
    app.add_handler(CommandHandler("voice", voice_command))

    app.run_webhook(
        listen="0.0.0.0",
        port=port,
        url_path="telegram",
        webhook_url=f"{render_url}/telegram",
        secret_token=webhook_secret
    )


if __name__ == "__main__":
    main()
