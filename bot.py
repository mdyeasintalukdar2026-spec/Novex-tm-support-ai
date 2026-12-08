import asyncio
import json
import logging
import os
import re
import threading
import urllib.request

from flask import Flask
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# =====================================================================
# ১. কনফিগারেশন (Environment Variable + Default Values)
# =====================================================================
DEFAULT_BOT_TOKEN = "9089373814:AAECetPwbHHKsSPMq5YxzPfu90DDTjUanJ4"
BOT_TOKEN = os.environ.get("BOT_TOKEN", DEFAULT_BOT_TOKEN).strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

BOT_USERNAME = "primevipsupport_bot"
SUPPORT_USERNAME = "Primesupportbd"
SUPPORT_ID = f"@{SUPPORT_USERNAME}"
OWNER_CONTACT_URL = f"https://t.me/{SUPPORT_USERNAME}"
RENDER_URL = os.environ.get("RENDER_URL", "https://novex-tm-support-ai.onrender.com").strip()

BRAND_NAME = "PRIME TRADER"
BANNER_IMAGE_URL = os.environ.get(
    "BANNER_IMAGE_URL",
    "https://i.postimg.cc/fRV0VDTk/IMG-20261208-190327-716.jpg",
).strip()
TUTORIAL_VIDEO_PATH = os.environ.get("TUTORIAL_VIDEO_PATH", "video_1.mp4").strip()
TUTORIAL_VIDEO_URL = os.environ.get("TUTORIAL_VIDEO_URL", "").strip()

PUBLIC_CHANNEL_LINK = "https://t.me/addlist/p8G6hoQNpb8xZTE1"
PRIVATE_VIP_CHANNEL_LINK = "https://t.me/+85bRB_Qjvac5NzJl"
BD_ACCOUNT_LINK = "https://market-qx.trade/sign-up/?lid=1435153"
WORLDWIDE_ACCOUNT_LINK = "https://broker-qx.pro/sign-up/?lid=1435153"
AFFILIATE_LID = "1435153"
PROMO_CODE = "WELCOME50"

# =====================================================================
# ২. মেসেজ টেমপ্লেটসমূহ (PRIME TRADER)
# =====================================================================
PRIME_INTRO_TEXT = (
    f"👑 স্বাগতম {BRAND_NAME} পরিবারে! 🌟\n"
    "📈 সঠিক মার্কেট বিশ্লেষণ, ক্যান্ডেলস্টিক শিক্ষা এবং সুশৃঙ্খল ট্রেডিং গাইডলাইন পাবেন এখানে।\n"
    "🎯 আমাদের কমিউনিটিতে যুক্ত হলে পাবেন নিয়মিত মার্কেট আপডেট ও অভিজ্ঞ গাইডেন্স।\n"
    "🛡️ রিস্ক ম্যানেজমেন্ট ও ধৈর্যশীল ট্রেডিংয়ের মাধ্যমে নিজের দক্ষতা বাড়ানোর সুযোগ পাবেন।\n"
    "💎 নতুনদের জন্য ধাপে ধাপে শেখার সুবিধা এবং অভিজ্ঞদের জন্য উন্নত অ্যানালাইসিস আলোচনা।\n"
    "🤝 যেকোনো প্রয়োজনে পাবেন সরাসরি সাপোর্ট ও সঠিক দিকনির্দেশনা।\n"
    "🚀 আজই নিজের ট্রেডিং যাত্রাকে আরও গুছিয়ে নিন ও আত্মবিশ্বাসের সাথে এগিয়ে যান।\n"
    f"✨ নিচের বাটন ব্যবহার করে VIP ACCESS, ভিডিও গাইড বা {BRAND_NAME} মেনু দেখুন!"
)

START_CHART_TEXT = (
    f"👑 {BRAND_NAME} — অফিসিয়াল ট্রেডিং ও VIP গাইড\n"
    "━━━━━━━━━━━━━━━━━━\n"
    "🔔 শুরু করতে আমাদের কমিউনিটি ও সাপোর্টের সাথে যুক্ত থাকুন:\n"
    f"📢 Public Channel: {PUBLIC_CHANNEL_LINK}\n"
    f"🎧 Owner / Support: {SUPPORT_ID}\n"
    "━━━━━━━━━━━━━━━━━━\n"
    "💎 চ্যানেল ও কমিউনিটিতে যুক্ত হলে যা যা পাবেন:\n\n"
    "» ৯৫% অ্যাকুরেসি ফোকাসড মার্কেট অ্যানালাইসিস ট্রেড 📊\n"
    "» পার্সোনাল লস রিকভারি গাইডলাইন ও মানি ম্যানেজমেন্ট 📈\n"
    "» ডেইলি কমিউনিটি সেশন ও লাইভ মার্কেট পর্যবেক্ষণ 🏆\n"
    "» প্রতিদিন নিয়মিত সিগন্যাল ও মার্কেট ইনসাইটস 🚀\n"
    "» কপি-ট্রেডিং ও প্রাইভেট সেশন গাইডেন্স 🔗\n\n"
    "📌 নিচের বাটন থেকে VIP ACCESS নিয়ম, অ্যাকাউন্ট ভিডিও গাইড অথবা Trader ID পাঠাতে পারবেন।\n"
    "💡 নোট: মার্কেট অ্যানালাইসিস (Pair + Time + UP/DOWN) সহজভাবে বোঝার জন্য সাজানো হয়; ঝুঁকি বুঝে ট্রেড করুন।"
)

VIP_ACCESS_CHART_TEXT = (
    f"❤️‍🔥 {BRAND_NAME} — VIP ACCESS চার্ট\n"
    "━━━━━━━━━━━━━━━━━━\n"
    "✅ আমাদের VIP চ্যানেলে জয়েন হওয়ার জন্য নিচে দেওয়া LINK থেকে ACCOUNT CREATE করুন\n"
    "📊 মিনিমাম $20 ডিপোজিট করলেই পেয়ে যাচ্ছেন আমাদের ফ্রি VIP ACCESS 🔥\n\n"
    "➡️ ACCOUNT CREATE LINK 🔗\n"
    f"🇧🇩 BD: {BD_ACCOUNT_LINK}\n"
    f"🌐 WORLDWIDE: {WORLDWIDE_ACCOUNT_LINK}\n\n"
    f"🎁 ৫০% FREE PROMOCODE: {PROMO_CODE} ✅\n"
    "[DEPOSIT MINIMUM $30] 📌\n\n"
    f"🔥 OUR PRIVATE CHANNEL LINK:\n"
    f"{PRIVATE_VIP_CHANNEL_LINK}\n\n"
    f"❤️ SEND TRADER ID / ANY INQUIRIES 👇\n"
    f"{SUPPORT_ID} 😎\n\n"
    "💎 রেফারেল লিংক থেকে অ্যাকাউন্ট খুললে কী কী সুবিধা পাবেন:\n"
    "• প্রাইভেট VIP সিগন্যাল ও মার্কেট লেভেল অ্যাক্সেস\n"
    "• লস রিকভারি ও ডিপোজিট/মানি ম্যানেজমেন্ট সাপোর্ট\n"
    "• লাইভ সেশন ও নিয়মিত গাইডলাইন\n\n"
    "👉 অ্যাকাউন্ট খোলা ও ডিপোজিট সম্পন্ন হলে নিচে 'ট্রেডার আইডি সেন্ড' বাটনে ক্লিক করুন।"
)

UID_PROMPT_TEXT = (
    f"🆔 {BRAND_NAME} — ট্রেডার আইডি (Trader ID) যাচাই\n"
    "━━━━━━━━━━━━━━━━━━\n"
    "📌 আপনি যদি আমাদের দেওয়া অফিসিয়াল রেফারেল লিংক থেকে অ্যাকাউন্ট ক্রিয়েট করে থাকেন, তবে নিচে আপনার **Trader ID (UID)** এবং বর্তমান ব্যালেন্স (যেমন: `12345678 - $25`) লিখে পাঠান।\n\n"
    "⚠️ সতর্কতা:\n"
    "• আমাদের লিংক ব্যতীত অন্য কোনো লিংক বা সরাসরি খোলা অ্যাকাউন্টের ID দিলে সেটি রেফারেল লিংকের আওতাভুক্ত নয় বলে গণ্য হবে।\n"
    "• ভেরিফিকেশনে কোনো সমস্যা হলে সরাসরি ওনার/সাপোর্ট {SUPPORT_ID}-এ যোগাযোগ করুন।"
)

TUTORIAL_VIDEO_CAPTION = (
    f"🎥 {BRAND_NAME} — অ্যাকাউন্ট ক্রিয়েট ও VIP জয়েন করার ভিডিও গাইড\n"
    "━━━━━━━━━━━━━━━━━━\n"
    "১. নিচের লিংক থেকে নতুন অ্যাকাউন্ট খুলুন:\n"
    f"🇧🇩 BD: {BD_ACCOUNT_LINK}\n"
    f"🌐 Worldwide: {WORLDWIDE_ACCOUNT_LINK}\n"
    f"২. প্রোমো কোড ব্যবহার করতে চাইলে: {PROMO_CODE} (মিনিমাম $30 ডিপোজিটে)\n"
    "৩. ডিপোজিট সম্পন্ন করে 'ট্রেডার আইডি সেন্ড' বাটনে ক্লিক করে আপনার ID পাঠান।"
)

SECTIONS_TEXT = {
    "about_community": (
        f"👑 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🌟 আমাদের কমিউনিটি সম্পর্কে\n\n"
        f"{BRAND_NAME} একটি ট্রেডিং লার্নিং ও সাপোর্ট কমিউনিটি। এখানে নতুন থেকে অভিজ্ঞ—সব পর্যায়ের সদস্যদের জন্য মার্কেট সম্পর্কে শেখা, বিশ্লেষণ করা এবং নিজেদের দক্ষতা উন্নত করার সুযোগ রয়েছে।\n\n"
        "🎯 আমাদের প্রধান কার্যক্রম\n\n"
        "📊 প্রতিদিন মার্কেট পর্যবেক্ষণ ও বিশ্লেষণ।\n"
        "📈 ক্যান্ডেলস্টিক ও চার্ট অ্যানালাইসিস শেখানো।\n"
        "🧠 ট্রেডিং স্ট্র্যাটেজি ও মার্কেট সাইকোলজি নিয়ে আলোচনা।\n"
        "📚 নতুনদের জন্য ধাপে ধাপে ট্রেডিং শিক্ষা।\n"
        "🔍 সাপোর্ট ও রেজিস্ট্যান্স বিশ্লেষণ।\n"
        "📡 লাইভ মার্কেট পর্যবেক্ষণ ও শিক্ষামূলক আলোচনা।\n"
        "🤝 অভিজ্ঞ সদস্যদের সঙ্গে জ্ঞান ও অভিজ্ঞতা বিনিময়।\n\n"
        "⚠️ মনে রাখবেন: কোনো মার্কেট বিশ্লেষণ বা সিগন্যাল নিশ্চিত লাভের নিশ্চয়তা দেয় না।"
    ),
    "trading_guide": (
        f"📚 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🎓 সম্পূর্ণ ট্রেডিং লার্নিং গাইড\n\n"
        "১. ট্রেডিংয়ের প্রাথমিক ধারণা ও মার্কেট মুভমেন্ট\n"
        "২. ক্যান্ডেলস্টিক গঠন, Body ও Wick বিশ্লেষণ\n"
        "৩. Support, Resistance ও Market Structure\n"
        "৪. RSI, EMA, MACD ও Bollinger Bands\n"
        "৫. Trend Analysis ও Price Action\n"
        "৬. Trading Psychology ও Risk Management\n\n"
        f"👑 {BRAND_NAME} • শিখুন • বুঝুন • দক্ষতা বাড়ান"
    ),
    "market_analysis": (
        f"📊 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🔍 মার্কেট অ্যানালাইসিস সেন্টার\n\n"
        "• Trend Analysis (Bullish, Bearish, Sideways)\n"
        "• Candlestick & Momentum Observation\n"
        "• Key Support/Resistance ও Breakout/Retest\n"
        "• High/Low Volatility ও News Impact সতর্কতা\n\n"
        "⚠️ প্রতিটি অ্যানালাইসিস সম্ভাবনাভিত্তিক; ঝুঁকি বুঝে সিদ্ধান্ত নিন।"
    ),
    "daily_updates": (
        f"📅 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🔔 DAILY COMMUNITY UPDATES\n\n"
        "🌅 Morning Market Update ও গুরুত্বপূর্ণ লেভেল\n"
        "📊 Daily Market Observation ও চার্ট রিভিউ\n"
        "📚 Daily Learning Session ও Risk Management\n"
        f"📢 সব আপডেট ও সাপোর্টের জন্য যোগাযোগ: {SUPPORT_ID}"
    ),
    "community_rules": (
        f"📜 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "👑 COMMUNITY RULES & GUIDELINES\n\n"
        "১. সম্মানজনক আচরণ বজায় রাখুন\n"
        "২. স্প্যাম ও অনুমতি ছাড়া বিজ্ঞাপন নিষিদ্ধ\n"
        "৩. ভুয়া তথ্য বা ভুয়া স্ক্রিনশট ছড়াবেন না\n"
        "৪. পাসওয়ার্ড বা OTP কারও সাথে শেয়ার করবেন না\n"
        "৫. নিজের সামর্থ্যের বাইরে ঝুঁকি নেবেন না"
    ),
    "contact_support": (
        f"🎧 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "💬 ওনার ও কাস্টমার সাপোর্টের সাথে যোগাযোগ\n\n"
        f"📲 অফিসিয়াল ওনার/সাপোর্ট আইডি: {SUPPORT_ID}\n"
        "আপনার অ্যাকাউন্ট, VIP ACCESS, ট্রেডার আইডি বা ট্রেডিং সংক্রান্ত যেকোনো বিষয়ে সরাসরি নিচের বাটনে ক্লিক করে ওনারের সাথে কথা বলতে পারেন।"
    ),
    "faq": (
        f"❓ {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "📌 সাধারণ প্রশ্নোত্তর (FAQ)\n\n"
        "• VIP পেতে কী করতে হবে?\n"
        "  আমাদের লিংক থেকে অ্যাকাউন্ট খুলে মিনিমাম $20 ডিপোজিট করে ট্রেডার আইডি পাঠাতে হবে।\n"
        "• প্রোমো কোড কী?\n"
        f"  {PROMO_CODE} (মিনিমাম $30 ডিপোজিটে)।\n"
        f"• সাপোর্ট আইডি: {SUPPORT_ID}"
    ),
    "risk_safety": (
        f"⚠️ {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🛡️ RISK & SAFETY\n\n"
        "• ট্রেডিংয়ে লাভ ও ক্ষতির ঝুঁকি উভয়ই থাকে।\n"
        "• কোনো সিগন্যাল বা অ্যানালাইসিস শতভাগ লাভের নিশ্চয়তা দেয় না।\n"
        "• আগে ডেমোতে অনুশীলন করুন এবং মানি ম্যানেজমেন্ট মেনে চলুন।"
    ),
    "ai_support": (
        f"💬 {BRAND_NAME} AI সাপোর্ট চালু আছে!\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"আপনার মনে যা প্রশ্ন আছে সরাসরি নিচে লিখে পাঠান—VIP ACCESS, অ্যাকাউন্ট বা ট্রেডিং বিষয়ে {BRAND_NAME} AI সাপোর্ট সাহায্য করবে।"
    ),
}

SYSTEM_INSTRUCTION = (
    f"তুমি '{BRAND_NAME}' (@{BOT_USERNAME})-এর অফিসিয়াল AI সাপোর্ট বট। "
    f"সবসময় '{BRAND_NAME}'-এর নামেই কথা বলবে, ভদ্র ও সহায়ক ভাষায় বাংলায় উত্তর দেবে। "
    f"ওনার/সাপোর্ট আইডি: {SUPPORT_ID}, পাবলিক চ্যানেল: {PUBLIC_CHANNEL_LINK}, "
    f"প্রাইভেট VIP চ্যানেল: {PRIVATE_VIP_CHANNEL_LINK}, "
    f"BD লিংক: {BD_ACCOUNT_LINK}, Worldwide লিংক: {WORLDWIDE_ACCOUNT_LINK}। "
    f"VIP নিয়ম: আমাদের লিংক থেকে অ্যাকাউন্ট খুলে মিনিমাম $20 ডিপোজিট করলে FREE VIP ACCESS পাওয়া যায়; "
    f"প্রোমো কোড '{PROMO_CODE}' (মিনিমাম $30 ডিপোজিটে)। "
    f"কোনো নিশ্চিত লাভের গ্যারান্টি দেবে না এবং প্রয়োজনে {SUPPORT_ID} উল্লেখ করবে।"
)

# =====================================================================
# ৩. Flask ওয়েব সার্ভার
# =====================================================================
web_app = Flask(__name__)


@web_app.route("/")
def home():
    return f"{BRAND_NAME} (@{BOT_USERNAME}) is ONLINE on {RENDER_URL}"


@web_app.route("/health")
def health():
    return "OK", 200


def run_web_server() -> None:
    port = int(os.environ.get("PORT", 10000))
    web_app.run(host="0.0.0.0", port=port, use_reloader=False)


# =====================================================================
# ৪. Gemini AI রেসপন্স ফাংশন
# =====================================================================
def generate_ai_reply(prompt_text: str) -> str:
    if not GEMINI_API_KEY:
        return (
            f"💙 {BRAND_NAME} সাপোর্ট বটে আপনাকে স্বাগতম!\n\n"
            "📌 আমাদের লিংক থেকে অ্যাকাউন্ট খুলে মিনিমাম $20 ডিপোজিট করলেই পাচ্ছেন FREE VIP ACCESS ✅\n"
            f"ওনার/সাপোর্টে যোগাযোগ করুন: {SUPPORT_ID}"
        )

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]},
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {"temperature": 0.7},
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        candidates = data.get("candidates") or []
        if candidates:
            parts = candidates[0].get("content", {}).get("parts") or []
            if parts and parts[0].get("text"):
                return parts[0]["text"].strip()
        return f"আমি {BRAND_NAME} সাপোর্ট বট। অনুগ্রহ করে আপনার প্রশ্নটি লিখুন।"
    except Exception as e:
        logging.error(f"[GEMINI API ERROR] {e}")
        return (
            f"💙 {BRAND_NAME} সাপোর্ট বটে আপনাকে স্বাগতম!\n\n"
            "📌 আমাদের লিংক থেকে অ্যাকাউন্ট খুলে মিনিমাম $20 ডিপোজিট করলেই পাচ্ছেন FREE VIP ACCESS ✅\n"
            f"ওনার/সাপোর্টে যোগাযোগ করুন: {SUPPORT_ID}"
        )


# =====================================================================
# ৫. বাটন মেনু ও মেসেজ হ্যান্ডলার
# =====================================================================
def main_menu_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("💎 VIP ACCESS", callback_data="vip_access")],
        [
            InlineKeyboardButton("🎬 অ্যাকাউন্ট ভিডিও গাইড", callback_data="send_video"),
            InlineKeyboardButton("🆔 ট্রেডার আইডি সেন্ড", callback_data="send_uid"),
        ],
        [
            InlineKeyboardButton("👑 About Community", callback_data="about_community"),
            InlineKeyboardButton("📚 Trading Guide", callback_data="trading_guide"),
        ],
        [
            InlineKeyboardButton("📊 Market Analysis", callback_data="market_analysis"),
            InlineKeyboardButton("📅 Daily Updates", callback_data="daily_updates"),
        ],
        [
            InlineKeyboardButton("📜 Community Rules", callback_data="community_rules"),
            InlineKeyboardButton("📞 ওনারের সাথে কন্টাক্ট", url=OWNER_CONTACT_URL),
        ],
        [
            InlineKeyboardButton("❓ FAQ", callback_data="faq"),
            InlineKeyboardButton("⚠️ Risk & Safety", callback_data="risk_safety"),
        ],
        [
            InlineKeyboardButton("💬 AI সাপোর্ট", callback_data="ai_support"),
            InlineKeyboardButton("🔄 Main Menu", callback_data="main_menu"),
        ],
        [
            InlineKeyboardButton("🇧🇩 BD Link", url=BD_ACCOUNT_LINK),
            InlineKeyboardButton("🌐 Worldwide", url=WORLDWIDE_ACCOUNT_LINK),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def vip_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton("🎬 ভিডিও গাইড দেখুন", callback_data="send_video"),
            InlineKeyboardButton("🆔 ট্রেডার আইডি সেন্ড", callback_data="send_uid"),
        ],
        [
            InlineKeyboardButton("🇧🇩 BD Account", url=BD_ACCOUNT_LINK),
            InlineKeyboardButton("🌐 Worldwide", url=WORLDWIDE_ACCOUNT_LINK),
        ],
        [
            InlineKeyboardButton("🔒 Private VIP Channel", url=PRIVATE_VIP_CHANNEL_LINK),
            InlineKeyboardButton("📞 ওনারের সাথে কন্টাক্ট", url=OWNER_CONTACT_URL),
        ],
        [InlineKeyboardButton("⬅️ Back to Main Menu", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def section_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("💎 VIP ACCESS", callback_data="vip_access")],
        [
            InlineKeyboardButton("🆔 ট্রেডার আইডি সেন্ড", callback_data="send_uid"),
            InlineKeyboardButton("📞 ওনারের সাথে কন্টাক্ট", url=OWNER_CONTACT_URL),
        ],
        [InlineKeyboardButton("⬅️ Back to Main Menu", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


async def send_or_edit_view(
    query,
    context: ContextTypes.DEFAULT_TYPE,
    text: str,
    reply_markup: InlineKeyboardMarkup,
    photo_url: str | None = None,
) -> None:
    try:
        await query.answer()
    except Exception:
        pass

    chat_id = query.message.chat.id if query.message else None
    if not chat_id:
        return

    if photo_url:
        try:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=photo_url,
                caption=text,
                reply_markup=reply_markup,
            )
            return
        except Exception as e:
            logging.warning(f"[PHOTO SEND WARNING] {e}")

    if query.message and not query.message.photo:
        try:
            await query.message.edit_text(
                text=text,
                reply_markup=reply_markup,
                disable_web_page_preview=True,
            )
            return
        except Exception:
            pass

    await context.bot.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=reply_markup,
        disable_web_page_preview=True,
    )


async def send_tutorial_video(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id if update.effective_chat else None
    if not chat_id:
        return

    try:
        await context.bot.send_chat_action(chat_id=chat_id, action="upload_video")
    except Exception:
        pass

    sent = False
    if TUTORIAL_VIDEO_PATH and os.path.exists(TUTORIAL_VIDEO_PATH):
        try:
            with open(TUTORIAL_VIDEO_PATH, "rb") as video_file:
                await context.bot.send_video(
                    chat_id=chat_id,
                    video=video_file,
                    caption=TUTORIAL_VIDEO_CAPTION,
                    reply_markup=vip_keyboard(),
                )
            sent = True
        except Exception as e:
            logging.error(f"[LOCAL VIDEO ERROR] {e}")

    if not sent and TUTORIAL_VIDEO_URL:
        try:
            await context.bot.send_video(
                chat_id=chat_id,
                video=TUTORIAL_VIDEO_URL,
                caption=TUTORIAL_VIDEO_CAPTION,
                reply_markup=vip_keyboard(),
            )
            sent = True
        except Exception as e:
            logging.error(f"[URL VIDEO ERROR] {e}")

    if not sent:
        await context.bot.send_message(
            chat_id=chat_id,
            text=(
                f"{TUTORIAL_VIDEO_CAPTION}\n\n"
                f"⚠️ সার্ভার ফোল্ডারে '{TUTORIAL_VIDEO_PATH}' ফাইলটি না পাওয়া গেলে GitHub রিপোজিটরিতে "
                f"`{TUTORIAL_VIDEO_PATH}` যুক্ত করুন অথবা `TUTORIAL_VIDEO_URL` সেট করুন।"
            ),
            reply_markup=vip_keyboard(),
            disable_web_page_preview=True,
        )


def verify_trader_id_submission(raw_text: str) -> tuple[bool, str, str]:
    """
    ইউজার যে ট্রেডার আইডি/মেসেজ পাঠাবে তা যাচাই করে।
    সাধারণত বৈধ UID ৫-১২ সংখ্যার হয়ে থাকে।
    """
    digits_match = re.search(r"\b\d{5,12}\b", raw_text)
    balance_match = re.search(r"\$?\s*(\d+(?:\.\d{1,2})?)", raw_text.replace(digits_match.group(0), "") if digits_match else raw_text)

    if not digits_match:
        return (
            False,
            "",
            (
                f"⚠️ **সতর্কতা:** বৈধ ট্রেডার আইডি পাওয়া যায়নি অথবা আপনার অ্যাকাউন্ট আমাদের অফিসিয়াল লিংক (`lid={AFFILIATE_LID}`) থেকে ক্রিয়েট করা নয়!\n\n"
                f"• অনুগ্রহ করে আমাদের দেওয়া লিংক থেকে অ্যাকাউন্ট খুলে সঠিক **Trader ID (৫-১২ সংখ্যার আইডি)** পাঠান।\n"
                f"• কোনো সমস্যা হলে সরাসরি ওনার/সাপোর্ট {SUPPORT_ID}-এ যোগাযোগ করুন।"
            ),
        )

    uid = digits_match.group(0)
    balance_info = f"${balance_match.group(1)}" if balance_match else "যাচাইাধীন (সিস্টেম/সাপোর্ট অনুযায়ী)"

    return (
        True,
        uid,
        (
            f"✅ **সাকসেসফুল! আপনার ট্রেডার আইডি যাচাইয়ের জন্য গৃহীত হয়েছে।**\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"🆔 **Trader ID:** `{uid}`\n"
            f"💰 **বর্তমান ব্যালেন্স স্ট্যাটাস:** {balance_info}\n"
            f"🔗 **রেফারেল কোড:** `lid={AFFILIATE_LID}`\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"🎉 আপনি আমাদের রেফারেল শর্ত পূরণ করলে প্রাইভেট VIP এক্সেস পাবেন।\n"
            f"🔥 Private VIP Channel: {PRIVATE_VIP_CHANNEL_LINK}\n"
            f"📞 আরও দ্রুত কনফার্মেশন বা ওনারের সাথে কথা বলতে যোগাযোগ করুন: {SUPPORT_ID}"
        ),
    )


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_chat:
        return
    context.user_data["awaiting_uid"] = False
    chat_id = update.effective_chat.id

    await update.message.reply_text(
        PRIME_INTRO_TEXT,
        disable_web_page_preview=True,
    )

    try:
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=BANNER_IMAGE_URL,
            caption=START_CHART_TEXT,
            reply_markup=main_menu_keyboard(),
        )
    except Exception as e:
        logging.warning(f"[START PHOTO WARNING] {e}")
        await update.message.reply_text(
            START_CHART_TEXT,
            reply_markup=main_menu_keyboard(),
            disable_web_page_preview=True,
        )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query:
        return

    data = query.data or "main_menu"

    if data == "main_menu":
        context.user_data["awaiting_uid"] = False
        await send_or_edit_view(
            query,
            context,
            START_CHART_TEXT,
            main_menu_keyboard(),
            photo_url=BANNER_IMAGE_URL,
        )
    elif data == "vip_access":
        context.user_data["awaiting_uid"] = False
        await send_or_edit_view(
            query, context, VIP_ACCESS_CHART_TEXT, vip_keyboard()
        )
    elif data == "send_video":
        try:
            await query.answer("ভিডিও গাইড পাঠানো হচ্ছে...")
        except Exception:
            pass
        await send_tutorial_video(update, context)
    elif data == "send_uid":
        context.user_data["awaiting_uid"] = True
        await send_or_edit_view(query, context, UID_PROMPT_TEXT, vip_keyboard())
    elif data in SECTIONS_TEXT:
        context.user_data["awaiting_uid"] = False
        await send_or_edit_view(
            query, context, SECTIONS_TEXT[data], section_keyboard()
        )
    else:
        context.user_data["awaiting_uid"] = False
        await send_or_edit_view(
            query,
            context,
            START_CHART_TEXT,
            main_menu_keyboard(),
            photo_url=BANNER_IMAGE_URL,
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    user_text = update.message.text.strip()
    chat_id = update.effective_chat.id

    if context.user_data.get("awaiting_uid"):
        context.user_data["awaiting_uid"] = False
        is_valid, uid, result_text = verify_trader_id_submission(user_text)
        if is_valid:
            logging.info(f"[UID SUBMITTED] chat_id={chat_id}, uid={uid}, raw={user_text}")
        await update.message.reply_text(
            result_text,
            reply_markup=vip_keyboard(),
            parse_mode="Markdown",
            disable_web_page_preview=True,
        )
        return

    try:
        await context.bot.send_chat_action(chat_id=chat_id, action="typing")
    except Exception:
        pass

    ai_reply = await asyncio.to_thread(generate_ai_reply, user_text)
    await update.message.reply_text(
        ai_reply,
        reply_markup=section_keyboard(),
        disable_web_page_preview=True,
    )


def clear_webhook_sync(token: str) -> None:
    try:
        url = f"https://api.telegram.org/bot{token}/deleteWebhook?drop_pending_updates=true"
        with urllib.request.urlopen(url, timeout=10) as resp:
            logging.info(f"[WEBHOOK] {resp.read().decode('utf-8')}")
    except Exception as e:
        logging.warning(f"[WEBHOOK WARNING] {e}")


def main() -> None:
    threading.Thread(target=run_web_server, daemon=True).start()
    clear_webhook_sync(BOT_TOKEN)

    logging.info(f"[POLLING ACTIVE] @{BOT_USERNAME} ({BRAND_NAME})")
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True,
        bootstrap_retries=5,
        close_loop=False,
    )


if __name__ == "__main__":
    main()
