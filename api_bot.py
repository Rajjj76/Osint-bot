# api_bot.py (fixed version)
import logging
import os
from urllib.parse import urlencode

import requests
from telegram import Update, ForceReply
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

# ---------- CONFIG ----------
BOT_TOKEN = os.environ.get("BOT_TOKEN")  # set your Telegram bot token in env var
API_BASE = "https://osint.stormx.pw/index.cpp"  # base url
DEFAULT_KEY = "dark"  # default key
# ----------------------------

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


def call_api(number: str, key: str = DEFAULT_KEY, timeout: int = 10):
    params = {"key": key, "number": number}
    url = f"{API_BASE}?{urlencode(params)}"
    try:
        resp = requests.get(url, timeout=timeout)
    except requests.RequestException as e:
        return {"ok": False, "error": f"Request failed: {e}"}

    result = {"ok": True, "status_code": resp.status_code}
    try:
        result["data"] = resp.json()
        result["format"] = "json"
    except Exception:
        result["data"] = resp.text
        result["format"] = "text"
    return result


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_html(
        rf"Hi {user.mention_html()}! Send me a phone number to lookup, or use /lookup &lt;number&gt;.",
        reply_markup=ForceReply(selective=True),
    )


async def lookup_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if not args:
        await update.message.reply_text("Usage: /lookup <phone_number>  (example: /lookup 7307132677)")
        return
    number = args[0].strip()
    await do_lookup_and_reply(update, number)


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()
    if text.isdigit() and 6 <= len(text) <= 15:
        await do_lookup_and_reply(update, text)
    else:
        await update.message.reply_text("Send a phone number (digits only) or use /lookup <number>.")


async def do_lookup_and_reply(update: Update, number: str):
    msg = await update.message.reply_text(f"Looking up {number} ...")
    api_res = call_api(number=number)
    if not api_res.get("ok"):
        await msg.edit_text(f"Error calling API: {api_res.get('error')}")
        return

    status = api_res.get("status_code")
    data = api_res.get("data")
    fmt = api_res.get("format")

    if status != 200:
        await msg.edit_text(f"API returned status {status}. Raw response:\n{data}")
        return

    if fmt == "json":
        try:
            if isinstance(data, dict):
                lines = []
                for k, v in data.items():
                    safe_key = str(k).replace("_", "\_").replace("*", "\*")
                    safe_val = str(v).replace("_", "\_").replace("*", "\*")
                    lines.append(f"*{safe_key}*: `{safe_val}`")
                text = "\n".join(lines)
            else:
                text = f"JSON response:\n`{data}`"
        except Exception:
            text = f"JSON response:\n`{data}`"
        await msg.edit_text(text, parse_mode="MarkdownV2")
    else:
        out = str(data)
        if len(out) > 1500:
            out = out[:1400] + "\n\n[output truncated]"
        await msg.edit_text(f"API response (text):\n{out}")


def main():
    if not BOT_TOKEN:
        raise RuntimeError("Please set BOT_TOKEN environment variable with your Telegram bot token.")
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("lookup", lookup_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    print("Bot started (long polling). Press Ctrl-C to stop.")
    app.run_polling()


if __name__ == "__main__":
    main()
