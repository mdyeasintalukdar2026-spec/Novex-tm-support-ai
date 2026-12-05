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
from google import genai
from google.genai import types

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# =====================================================================
# ১. কনফিগারেশন (Bot Token, Gemini API Key ও Render সার্ভার)
# =====================================================================
PRIMARY_BOT_TOKEN = "9266779435:AAEioo3HleKRlzSmkHUAf7SvW9ufk7p3oWg"
BOT_TOKEN = (os.environ.get("BOT_TOKEN") or PRIMARY_BOT_TOKEN).strip()

GEMINI_API_KEY = (
    os.environ.get("GEMINI_API_KEY")
    or "AQ.Ab8RN6KBFrTcSqlBDkXXdKIJH9xjgMgDFU0Z_8Po6VudHoHZcg"
).strip()

RENDER_URL = (
    os.environ.get("RENDER_EXTERNAL_URL")
    or "https://novex-tm-support-ai.onrender.com"
).strip().rstrip("/")

KEEP_ALIVE_INTERVAL = int(os.environ.get("KEEP_ALIVE_INTERVAL", "300"))

BRAND_NAME = "প্রাইম ট্রেডার"
ACCOUNT_LINK = "https://example.com/prime-trader-link"
VIP_DETAILS = (
    f"💎 {BRAND_NAME} VIP গ্রুপ ও সুবিধা\n\n"
    f"• {BRAND_NAME} সদস্যদের জন্য গাইডলাইন ও নিয়মিত আপডেট\n"
    f"• অ্যাকাউন্ট ও সেটআপ সংক্রান্ত অগ্রাধিকার সাপোর্ট\n"
    f"• কমিউনিটি রিসোর্স ও ধাপে ধাপে সহায়তা\n\n"
    f"📌 বিদ্রঃ ট্রেডিংয়ে ঝুঁকি রয়েছে। নিজ দায়িত্বে ও নিয়ম মেনে সিদ্ধান্ত নেবেন।"
)

SYSTEM_INSTRUCTION = f"""
তুমি '{BRAND_NAME}'-এর অফিসিয়াল AI সাপোর্ট এবং গাইড অ্যাসিস্ট্যান্ট।
সবসময় '{BRAND_NAME}'-এর নামেই কথা বলবে, নিজের পরিচয় '{BRAND_NAME} AI সাপোর্ট' হিসেবে দেবে এবং ভদ্র, স্পষ্ট ও সহায়ক ভাষায় উত্তর দেবে।

তোমার দায়িত্ব:
১. ইউজারের যেকোনো সাধারণ প্রশ্ন, জিজ্ঞাসা বা সাপোর্টের পরিষ্কার ও গঠনমূলক উত্তর দেওয়া।
২. অ্যাকাউন্ট ক্রিয়েট, অফিশিয়াল লিংক, সুবিধা এবং VIP গ্রুপ সম্পর্কে জানতে চাইলে '{BRAND_NAME}'-এর গাইডলাইন ও সুবিধাগুলো সুন্দরভাবে তুলে ধরা।
৩. কোনো নিশ্চিত লাভ বা অবাস্তব প্রতিশ্রুতি না দেওয়া এবং ঝুঁকি সম্পর্কে সচেতন থাকা।
৪. ব্যক্তিগত বা অ্যাকাউন্ট-সংক্রান্ত জটিল বিষয়ে অ্যাডমিন সাপোর্টের সাথে যোগাযোগের পরামর্শ দেওয়া।
"""

# =====================================================================
# ২. Flask ওয়েব সার্ভার ও ২৪ ঘণ্টা Keep-Alive
# =====================================================================
web_app = Flask(__name__)


@web_app.route("/")
def home():
    return f"{BRAND_NAME} AI Support Bot is running on {RENDER_URL}"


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
            logging.warning(f"[KEEP-ALIVE] Ping skipped/failed: {e}")
        time.sleep(KEEP_ALIVE_INTERVAL)


# =====================================================================
# ৩. টোকেন ও Webhook যাচাই
# =====================================================================
def verify_and_prepare_bot(token: str) -> tuple[bool, str]:
    try:
        get_me_url = f"https://api.telegram.org/bot{token}/getMe"
        with urllib.request.urlopen(get_me_url, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if not data.get("ok"):
            return False, f"Invalid token response: {data}"
        username = data.get("result", {}).get("username", "unknown")
    except Exception as e:
        return False, f"getMe failed: {e}"

    try:
        del_wh_url = (
            f"https://api.telegram.org/bot{token}/deleteWebhook?drop_pending_updates=true"
        )
        with urllib.request.urlopen(del_wh_url, timeout=10) as resp:
            wh_data = json.loads(resp.read().decode("utf-8"))
        logging.info(f"[WEBHOOK] deleteWebhook -> {wh_data}")
    except Exception as e:
        logging.warning(f"[WEBHOOK] deleteWebhook warning: {e}")

    return True, username


# =====================================================================
# ৪. বট মেনু ও রেসপন্স হ্যান্ডলার
# =====================================================================
def main_menu_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(
                "🔗 অ্যাকাউন্ট ক্রিয়েট করুন", callback_data="create_account"
            )
        ],
        [
            InlineKeyboardButton("💎 VIP গ্রুপ সুবিধা", callback_data="vip_info"),
            InlineKeyboardButton("🎁 অফার ও সুবিধাসমূহ", callback_data="benefits"),
        ],
        [
            InlineKeyboardButton("💬 AI সাপোর্ট (প্রশ্ন করুন)", callback_data="ai_help"),
            InlineKeyboardButton("👨‍💻 অ্যাডমিন সাপোর্ট", callback_data="admin_help"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


async def send_safe_reply(
    target_message, text: str, reply_markup: InlineKeyboardMarkup
) -> None:
    try:
        await target_message.reply_text(
            text, reply_markup=reply_markup, parse_mode="Markdown"
        )
    except Exception:
        # Markdown-এ কোনো চিহ্নে সমস্যা হলে সাধারণ টেক্সটে পাঠাবে
        plain_text = text.replace("**", "").replace("*", "")
        await target_message.reply_text(plain_text, reply_markup=reply_markup)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    user_name = update.effective_user.first_name if update.effective_user else "ট্রেডার"
    welcome_text = (
        f"স্বাগতম {BRAND_NAME}-এ, {user_name}! 🚀✨\n\n"
        f"আমি {BRAND_NAME}-এর অফিসিয়াল AI সাপোর্ট বট। আপনার যেকোনো প্রশ্ন, "
        f"গাইডলাইন, অ্যাকাউন্ট তৈরি কিংবা VIP সাপোর্টে আমি সবসময় পাশে আছি।\n\n"
        f"আমাদের লিংক থেকে অ্যাকাউন্ট তৈরি করলে যা যা পাবেন:\n"
        f"• ✅ ধাপে ধাপে সঠিক সেটআপ ও সাপোর্ট গাইডলাইন\n"
        f"• ✅ {BRAND_NAME} কমিউনিটির বিশেষ আপডেট ও রিসোর্স\n"
        f"• ✅ VIP গ্রুপে যুক্ত হওয়ার সহজ প্রক্রিয়া ও সহায়তা\n\n"
        f"নিচের বাটন থেকে অপশন বেছে নিন অথবা সরাসরি নিচে আপনার প্রশ্ন লিখে পাঠান! 👇"
    )
    await send_safe_reply(update.message, welcome_text, main_menu_keyboard())


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query or not query.message:
        return
    await query.answer()
    data = query.data

    if data == "create_account":
        text = (
            f"🔗 {BRAND_NAME} — অ্যাকাউন্ট ক্রিয়েট গাইড\n\n"
            f"নিচের অফিশিয়াল লিংক থেকে আপনার অ্যাকাউন্ট তৈরি করুন:\n"
            f"👉 {ACCOUNT_LINK}\n\n"
            f"কেন আমাদের লিংক ব্যবহার করবেন?\n"
            f"• নির্ভুলভাবে অ্যাকাউন্ট সেটআপ ও সাপোর্ট পাবেন\n"
            f"• {BRAND_NAME}-এর নিয়মিত আপডেট ও গাইডলাইন পাবেন\n"
            f"• VIP প্রক্রিয়ায় যুক্ত হতে সহজ সহায়তা পাবেন"
        )
    elif data == "vip_info":
        text = VIP_DETAILS
    elif data == "benefits":
        text = (
            f"🎁 {BRAND_NAME} — সুবিধাসমূহ\n\n"
            f"• ২৪/৭ স্মার্ট AI সাপোর্ট যেকোনো সাধারণ ও টেকনিক্যাল প্রশ্নে\n"
            f"• নতুনদের জন্য পরিষ্কার গাইডলাইন ও স্টেপ-বাই-স্টেপ সাহায্য\n"
            f"• নিয়মিত কমিউনিটি আপডেট ও VIP সাপোর্ট অ্যাক্সেস"
        )
    elif data == "ai_help":
        text = (
            f"💬 {BRAND_NAME} AI সাপোর্ট চালু আছে!\n\n"
            f"আপনার মনে যা প্রশ্ন আছে সরাসরি লিখে পাঠান। আমি {BRAND_NAME}-এর পক্ষ থেকে "
            f"সব ধরনের বিষয়ে উত্তর দেব।"
        )
    elif data == "admin_help":
        text = (
            f"👨‍💻 {BRAND_NAME} অ্যাডমিন সাপোর্ট\n\n"
            f"ব্যক্তিগত বা বিশেষ কোনো বিষয়ে সরাসরি অ্যাডমিনের সাহায্য প্রয়োজন হলে "
            f"আমাদের নির্ধারিত সাপোর্ট চ্যানেল বা অ্যাডমিনের সাথে যোগাযোগ করুন।"
        )
    else:
        text = f"{BRAND_NAME}-এ আপনাকে স্বাগতম!"

    try:
        await query.edit_message_text(text=text, reply_markup=main_menu_keyboard())
    except Exception:
        await send_safe_reply(query.message, text, main_menu_keyboard())


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    user_text = update.message.text.strip()
    chat_id = update.effective_chat.id

    history = context.user_data.get("chat_history", [])
    history.append({"role": "user", "text": user_text})
    history = history[-10:]

    contents = [
        types.Content(
            role="user" if item["role"] == "user" else "model",
            parts=[types.Part.from_text(text=item["text"])],
        )
        for item in history
    ]

    try:
        await context.bot.send_chat_action(chat_id=chat_id, action="typing")
    except Exception:
        pass

    try:
        ai_client = genai.Client(api_key=GEMINI_API_KEY)
        response = ai_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
            ),
        )
        reply_text = (
            response.text
            or f"দুঃখিত, এই মুহূর্তে {BRAND_NAME} AI উত্তর তৈরি করতে পারেনি।"
        )
        history.append({"role": "model", "text": reply_text})
        context.user_data["chat_history"] = history[-10:]
        await send_safe_reply(update.message, reply_text, main_menu_keyboard())
    except Exception as e:
        logging.error(f"[GEMINI ERROR] {e}")
        fallback_text = (
            f"⚠️ {BRAND_NAME} AI সাময়িকভাবে ব্যস্ত আছে। অনুগ্রহ করে কিছুক্ষণ পর আবার চেষ্টা করুন "
            f"অথবা নিচের বাটন থেকে অপশন বেছে নিন।"
        )
        await send_safe_reply(update.message, fallback_text, main_menu_keyboard())


# =====================================================================
# ৫. মেইন রানার
# =====================================================================
def main() -> None:
    # ১) Render পোর্ট ও হেলথ চেকের জন্য Flask সার্ভার সবার আগে চালু
    threading.Thread(target=run_web_server, daemon=True).start()
    # ২) ২৪ ঘণ্টা সজাগ রাখার Keep-Alive থ্রেড চালু
    threading.Thread(target=keep_server_awake, daemon=True).start()

    # ৩) টেলিগ্রাম টোকেন যাচাই ও পুরোনো Webhook পরিষ্কার
    ok, info = verify_and_prepare_bot(BOT_TOKEN)
    if not ok:
        logging.error(f"[BOT DISABLED] {info}")
        logging.error("Web server is still alive. Update BOT_TOKEN from @BotFather and redeploy.")
        while True:
            time.sleep(60)

    logging.info(f"[BOT ACTIVE] @{info} ready for {BRAND_NAME}")

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
