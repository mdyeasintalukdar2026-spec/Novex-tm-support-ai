import os
import time
import logging
import threading
import urllib.request
import json
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# =====================================================================
# ১. বট টোকেন, ইউজারনেম, Gemini API Key ও রিমোট সার্ভার কনফিগারেশন
# =====================================================================
PRIMARY_BOT_TOKEN = "9089373814:AAECetPwbHHKsSPMq5YxzPfu90DDTjUanJ4"
BOT_TOKEN = (os.environ.get("BOT_TOKEN") or PRIMARY_BOT_TOKEN).strip()
BOT_USERNAME = "primevipsupport_bot"
BOT_URL = f"https://t.me/{BOT_USERNAME}"

GEMINI_API_KEY = (
    os.environ.get("GEMINI_API_KEY")
    or "AQ.Ab8RN6KBFrTcSqlBDkXXdKIJH9xjgMgDFU0Z_8Po6VudHoHZcg"
).strip()

RENDER_URL = (
    os.environ.get("RENDER_EXTERNAL_URL")
    or "https://novex-tm-support-ai.onrender.com"
).strip().rstrip("/")

KEEP_ALIVE_INTERVAL = int(os.environ.get("KEEP_ALIVE_INTERVAL", "300"))

# প্রাইম ট্রেডার ব্র্যান্ড ও লিংকসমূহ
BRAND_NAME = "প্রাইম ট্রেডার"
PUBLIC_CHANNEL_LINK = "https://t.me/addlist/p8G6hoQNpb8xZTE1"
BD_ACCOUNT_LINK = "https://market-qx.trade/sign-up/?lid=1435153"
WORLDWIDE_ACCOUNT_LINK = "https://broker-qx.pro/sign-up/?lid=1435153"
VIP_GROUP_LINK = "https://t.me/addlist/p8G6hoQNpb8xZTE1"

START_MESSAGE_TEXT = (
    "💙ASSALAMUALAIKUM\n"
    " BROTHER/SISTER !!   🎆 \n\n"
    "🍸 আপনার মেসেজটি রিসিভ করা হয়েছে। অনলাইনে আসলেই রিপ্লাই দেওয়া হবে ইনশাআল্লাহ। 🤍🤍\n\n"
    "➡️ কিভাবে আপনাকে সাহায্য করতে পারি জানাবেন? ‼️\n\n"
    f"🚀OUR ALL PUBLIC CHANNEL LINK➡️ \n"
    f"{PUBLIC_CHANNEL_LINK}\n\n"
    "🚀 ACCOUNT CREATE LINK: 👉 \n"
    f"🔗{BD_ACCOUNT_LINK} [BD🇧🇩]\n\n"
    f"🔗{WORLDWIDE_ACCOUNT_LINK} [WORLDWIDE🌎]\n\n"
    "📊 VIP JOIN INFO 👇\n"
    "📌আমাদের লিংক থেকে অ্যাকাউন্ট খুলে\n"
    "ANY AMOUNT DEPOSIT করলেই পেয়ে জাচ্ছেন ফ্রি VIP ACCESS ✅\n\n"
    "🎉 VIP ACCESS পেতে চান?\n\n"
    "যারা VIP Access নিতে চান, তারা আমাদের বটের VIP ACCESS বাটনে ক্লিক করুন। বাটনে ক্লিক করলেই পেয়ে যাবেন আমাদের VIP Access!\n\n"
    "🔥 তাহলে আর দেরি কেন? এখনই VIP ACCESS বাটনে ক্লিক করুন এবং আমাদের VIP-তে যুক্ত হয়ে যান!"
)

VIP_ACCESS_CHART_TEXT = (
    f"💎 {BRAND_NAME} — VIP ACCESS চার্ট ও গাইডলাইন\n"
    "━━━━━━━━━━━━━━━━━━━━━━\n"
    "• স্ট্যাটাস: FREE VIP ACCESS UNLOCKED ✅\n"
    "• শর্ত: আমাদের লিংক থেকে অ্যাকাউন্ট খুলে ANY AMOUNT DEPOSIT\n"
    f"• VIP / কমিউনিটি গ্রুপ লিংক: {VIP_GROUP_LINK}\n"
    "• সাপোর্ট বট: @primevipsupport_bot\n"
    "━━━━━━━━━━━━━━━━━━━━━━\n"
    "📌 অ্যাকাউন্ট লিংকসমূহ:\n"
    f"🇧🇩 BD: {BD_ACCOUNT_LINK}\n"
    f"🌎 Worldwide: {WORLDWIDE_ACCOUNT_LINK}\n\n"
    "💬 আপনার অ্যাকাউন্ট বা VIP সংক্রান্ত কোনো প্রশ্ন থাকলে সরাসরি নিচে লিখে পাঠান—প্রাইম ট্রেডার AI সাপোর্ট সাহায্য করবে!"
)

SYSTEM_INSTRUCTION = f"""
তুমি '{BRAND_NAME}' (@{BOT_USERNAME})-এর অফিসিয়াল AI সাপোর্ট বট।
সবসময় '{BRAND_NAME}'-এর নামেই কথা বলবে, ভদ্র ও সহায়ক ভাষায় উত্তর দেবে।

প্রয়োজনীয় তথ্য:
- পাবলিক চ্যানেল লিংক: {PUBLIC_CHANNEL_LINK}
- অ্যাকাউন্ট লিংক (BD): {BD_ACCOUNT_LINK}
- অ্যাকাউন্ট লিংক (Worldwide): {WORLDWIDE_ACCOUNT_LINK}
- VIP JOIN INFO: আমাদের লিংক থেকে অ্যাকাউন্ট খুলে ANY AMOUNT DEPOSIT করলেই ফ্রি VIP ACCESS পাওয়া যায়।

যেকোনো সাধারণ বা সাপোর্ট প্রশ্নের পরিষ্কার উত্তর দেবে এবং প্রাসঙ্গিকভাবে অ্যাকাউন্ট লিংক ও VIP ACCESS বাটনের কথা মনে করিয়ে দেবে। কোনো নিশ্চিত লাভের গ্যারান্টি দেবে না।
"""

# =====================================================================
# ২. Flask ওয়েব সার্ভার ও ২৪ ঘণ্টা Keep-Alive
# =====================================================================
web_app = Flask(__name__)


@web_app.route("/")
def home():
    return f"{BRAND_NAME} (@{BOT_USERNAME}) is running 24/7 on {RENDER_URL}"


@web_app.route("/health")
def health():
    return "OK", 200


def run_web_server() -> None:
    port = int(os.environ.get("PORT", 10000))
    web_app.run(host="0.0.0.0", port=port, use_reloader=False)


def keep_server_awake() -> None:
    ping_url = f"{RENDER_URL}/health"
    time.sleep(15)
    while True:
        try:
            req = urllib.request.Request(ping_url, method="GET")
            with urllib.request.urlopen(req, timeout=15) as resp:
                logging.info(f"[KEEP-ALIVE] {ping_url} -> {resp.status}")
        except Exception as e:
            logging.warning(f"[KEEP-ALIVE] Ping warning: {e}")
        time.sleep(KEEP_ALIVE_INTERVAL)


# =====================================================================
# ৩. Gemini AI নিরাপদ কল ফাংশন
# =====================================================================
def generate_ai_reply(prompt_text: str) -> str:
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt_text,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
            ),
        )
        if response and getattr(response, "text", None):
            return response.text.strip()
        return f"আমি {BRAND_NAME} সাপোর্ট বট। অনুগ্রহ করে আপনার প্রশ্নটি লিখুন।"
    except Exception as e:
        logging.error(f"[GEMINI ERROR] {e}")
        return (
            f"💙 {BRAND_NAME} সাপোর্ট বটে আপনাকে স্বাগতম!\n\n"
            f"📌 আমাদের লিংক থেকে অ্যাকাউন্ট খুলে ANY AMOUNT DEPOSIT করলেই পাচ্ছেন FREE VIP ACCESS ✅\n"
            f"নিচের VIP ACCESS বাটনে ক্লিক করে বিস্তারিত চার্ট ও গ্রুপ লিংক দেখুন।"
        )


# =====================================================================
# ৪. টেলিগ্রাম বট যাচাই ও হ্যান্ডলারসমূহ
# =====================================================================
def verify_telegram_token(token: str) -> tuple[bool, str]:
    try:
        url = f"https://api.telegram.org/bot{token}/getMe"
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if data.get("ok"):
            return True, data.get("result", {}).get("username", BOT_USERNAME)
        return False, f"Token rejected: {data}"
    except Exception as e:
        return False, f"Token check error: {e}"


def clear_webhook(token: str) -> None:
    try:
        url = f"https://api.telegram.org/bot{token}/deleteWebhook?drop_pending_updates=true"
        with urllib.request.urlopen(url, timeout=10) as resp:
            logging.info(f"[WEBHOOK CLEARED] {resp.read().decode('utf-8')}")
    except Exception as e:
        logging.warning(f"[WEBHOOK WARNING] {e}")


def main_menu_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton("💎 VIP ACCESS", callback_data="vip_access")
        ],
        [
            InlineKeyboardButton("🇧🇩 BD Account Link", url=BD_ACCOUNT_LINK),
            InlineKeyboardButton("🌎 Worldwide Link", url=WORLDWIDE_ACCOUNT_LINK),
        ],
        [
            InlineKeyboardButton("🚀 Public Channel", url=PUBLIC_CHANNEL_LINK),
            InlineKeyboardButton("💬 AI সাপোর্ট", callback_data="ai_support"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    await update.message.reply_text(
        START_MESSAGE_TEXT,
        reply_markup=main_menu_keyboard(),
        disable_web_page_preview=True,
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query or not query.message:
        return
    await query.answer()

    if query.data == "vip_access":
        await query.message.reply_text(
            VIP_ACCESS_CHART_TEXT,
            reply_markup=main_menu_keyboard(),
            disable_web_page_preview=True,
        )
    elif query.data == "ai_support":
        help_text = (
            f"💬 {BRAND_NAME} AI সাপোর্ট চালু আছে!\n\n"
            "আপনার মনে যা প্রশ্ন আছে সরাসরি লিখে পাঠান—অ্যাকাউন্ট খোলা, ডিপোজিট, VIP ACCESS বা যেকোনো বিষয়ে আমি সাহায্য করব।"
        )
        await query.message.reply_text(
            help_text,
            reply_markup=main_menu_keyboard(),
            disable_web_page_preview=True,
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    user_text = update.message.text.strip()
    chat_id = update.effective_chat.id

    try:
        await context.bot.send_chat_action(chat_id=chat_id, action="typing")
    except Exception:
        pass

    ai_reply = generate_ai_reply(user_text)
    await update.message.reply_text(
        ai_reply,
        reply_markup=main_menu_keyboard(),
        disable_web_page_preview=True,
    )


# =====================================================================
# ৫. মেইন রানার
# =====================================================================
def main() -> None:
    threading.Thread(target=run_web_server, daemon=True).start()
    threading.Thread(target=keep_server_awake, daemon=True).start()

    ok, info = verify_telegram_token(BOT_TOKEN)
    if not ok:
        logging.error(f"[TOKEN STATUS] {info}")
        while True:
            time.sleep(60)

    clear_webhook(BOT_TOKEN)
    logging.info(f"[BOT ONLINE] @{info} ({BRAND_NAME}) ready!")

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
