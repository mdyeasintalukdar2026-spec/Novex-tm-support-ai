import os
import asyncio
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
# ১. বট টোকেন, ইউজারনেম, সাপোর্ট আইডি, Gemini Key ও সার্ভার কনফিগারেশন
# =====================================================================
BOT_TOKEN = "9089373814:AAECetPwbHHKsSPMq5YxzPfu90DDTjUanJ4"
GEMINI_API_KEY = "AQ.Ab8RN6KBFrTcSqlBDkXXdKIJH9xjgMgDFU0Z_8Po6VudHoHZcg"
BOT_USERNAME = "primevipsupport_bot"
SUPPORT_ID = "@Primesupportbd"

os.environ["BOT_TOKEN"] = BOT_TOKEN
os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY

RENDER_URL = "https://novex-tm-support-ai.onrender.com"
KEEP_ALIVE_INTERVAL = 240  # প্রতি ৪ মিনিটে Keep-Alive পিং

BRAND_NAME = "PRIME TRADER"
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
    "🔥 তাহলে আর দেরি কেন? এখনই VIP ACCESS বাটনে ক্লিক করুন এবং আমাদের VIP-তে যুক্ত হয়ে যান!\n\n"
    f"👑 {BRAND_NAME} • Learn With Knowledge"
)

VIP_ACCESS_CHART_TEXT = (
    f"💎 {BRAND_NAME} — VIP ACCESS চার্ট ও গাইডলাইন\n"
    "━━━━━━━━━━━━━━━━━━\n"
    "• স্ট্যাটাস: FREE VIP ACCESS UNLOCKED ✅\n"
    "• শর্ত: আমাদের লিংক থেকে অ্যাকাউন্ট খুলে ANY AMOUNT DEPOSIT\n"
    f"• VIP / কমিউনিটি গ্রুপ লিংক: {VIP_GROUP_LINK}\n"
    f"• সাপোর্ট আইডি: {SUPPORT_ID}\n"
    f"• সাপোর্ট বট: @{BOT_USERNAME}\n"
    "━━━━━━━━━━━━━━━━━━\n"
    "📌 অ্যাকাউন্ট লিংকসমূহ:\n"
    f"🇧🇩 BD: {BD_ACCOUNT_LINK}\n"
    f"🌎 Worldwide: {WORLDWIDE_ACCOUNT_LINK}\n\n"
    f"💬 আপনার অ্যাকাউন্ট বা VIP সংক্রান্ত কোনো প্রশ্ন থাকলে সরাসরি নিচে লিখে পাঠান—{BRAND_NAME} AI সাপোর্ট সাহায্য করবে!"
)

SECTIONS_TEXT = {
    "about_community": (
        f"👑 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🌟 আমাদের কমিউনিটি সম্পর্কে\n\n"
        f"{BRAND_NAME} একটি ট্রেডিং লার্নিং ও সাপোর্ট কমিউনিটি। এখানে নতুন থেকে অভিজ্ঞ—সব পর্যায়ের সদস্যদের জন্য মার্কেট সম্পর্কে শেখা, বিশ্লেষণ করা এবং নিজেদের দক্ষতা উন্নত করার সুযোগ রয়েছে।\n\n"
        "আমাদের মূল লক্ষ্য হলো সদস্যদের সঠিক জ্ঞান, বাস্তবভিত্তিক শিক্ষা এবং দায়িত্বশীল ট্রেডিং সম্পর্কে ধারণা দেওয়া।\n\n"
        "🎯 আমাদের প্রধান কার্যক্রম\n\n"
        "📊 প্রতিদিন মার্কেট পর্যবেক্ষণ ও বিশ্লেষণ।\n"
        "📈 ক্যান্ডেলস্টিক ও চার্ট অ্যানালাইসিস শেখানো।\n"
        "🧠 ট্রেডিং স্ট্র্যাটেজি ও মার্কেট সাইকোলজি নিয়ে আলোচনা।\n"
        "📚 নতুনদের জন্য ধাপে ধাপে ট্রেডিং শিক্ষা।\n"
        "🔍 সাপোর্ট ও রেজিস্ট্যান্স বিশ্লেষণ।\n"
        "📡 লাইভ মার্কেট পর্যবেক্ষণ ও শিক্ষামূলক আলোচনা।\n"
        "📌 প্রতিদিন গুরুত্বপূর্ণ মার্কেট আপডেট।\n"
        "💬 সদস্যদের বিভিন্ন প্রশ্নের উত্তর ও প্রয়োজনীয় সহযোগিতা।\n"
        "🤝 অভিজ্ঞ সদস্যদের সঙ্গে জ্ঞান ও অভিজ্ঞতা বিনিময়।\n\n"
        "💎 আমাদের বিশেষ বৈশিষ্ট্য\n\n"
        "• নিয়মিত শিক্ষামূলক কার্যক্রম।\n"
        "• বাস্তব চার্ট নিয়ে আলোচনা।\n"
        "• ভুল থেকে শেখার সুযোগ।\n"
        "• ঝুঁকি ব্যবস্থাপনার ওপর গুরুত্ব।\n"
        "• বন্ধুত্বপূর্ণ ও সহযোগিতাপূর্ণ পরিবেশ।\n\n"
        "❤️ আমাদের বিশ্বাস\n\n"
        "শুধু সিগন্যাল অনুসরণ নয়, বরং মার্কেট বোঝা, নিজের সিদ্ধান্ত নেওয়া এবং দায়িত্বশীলভাবে শেখাই প্রকৃত উন্নতির পথ।\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"{BRAND_NAME}\n"
        "Learn • Analyze • Improve\n\n"
        "⚠️ মনে রাখবেন: কোনো মার্কেট বিশ্লেষণ বা সিগন্যাল নিশ্চিত লাভের নিশ্চয়তা দেয় না।"
    ),
    "trading_guide": (
        f"📚 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🎓 সম্পূর্ণ ট্রেডিং লার্নিং গাইড\n\n"
        "ট্রেডিং সম্পর্কে সঠিক ধারণা অর্জন করতে হলে প্রথমে মার্কেটের মৌলিক বিষয়গুলো বুঝতে হবে।\n"
        "আমাদের এই গাইডে গুরুত্বপূর্ণ বিষয়গুলো সহজ বাংলায় তুলে ধরা হয়েছে।\n\n"
        "১. ট্রেডিংয়ের প্রাথমিক ধারণা\n"
        "• ট্রেডিং কী?\n"
        "• মার্কেট কীভাবে কাজ করে?\n"
        "• বাইনারি অপশন কী?\n"
        "• প্রাইস মুভমেন্ট কী?\n"
        "• টাইমফ্রেম কী?\n\n"
        "২. ক্যান্ডেলস্টিক শিক্ষা\n"
        "• ক্যান্ডেল কী?\n"
        "• Bullish ও Bearish Candle।\n"
        "• Body ও Wick কী?\n"
        "• ক্যান্ডেল ক্লোজিং কী?\n"
        "• ক্যান্ডেল প্যাটার্নের প্রাথমিক ধারণা।\n\n"
        "৩. টেকনিক্যাল অ্যানালাইসিস\n"
        "• Support ও Resistance।\n"
        "• Trend Line।\n"
        "• Market Structure।\n"
        "• Higher High ও Lower Low।\n"
        "• Breakout ও False Breakout।\n\n"
        "৪. ইন্ডিকেটর শিক্ষা\n"
        "• RSI।\n"
        "• EMA।\n"
        "• MACD।\n"
        "• Bollinger Bands।\n"
        "• Moving Average।\n\n"
        "৫. মার্কেট অ্যানালাইসিস\n"
        "• আপট্রেন্ড ও ডাউনট্রেন্ড।\n"
        "• Sideways Market।\n"
        "• Price Action।\n"
        "• মার্কেট ভোলাটিলিটি।\n"
        "• গুরুত্বপূর্ণ মার্কেট লেভেল।\n\n"
        "৬. ট্রেডিং সাইকোলজি\n"
        "• ধৈর্য ধরে সিদ্ধান্ত নেওয়া।\n"
        "• আবেগ নিয়ন্ত্রণ।\n"
        "• অতিরিক্ত আত্মবিশ্বাস এড়িয়ে চলা।\n"
        "• ক্ষতির পর তাড়াহুড়া না করা।\n\n"
        "৭. Risk Management\n"
        "• ঝুঁকি সম্পর্কে ধারণা।\n"
        "• মূলধন সংরক্ষণের গুরুত্ব।\n"
        "• Demo Practice।\n"
        "• দৈনিক ঝুঁকির সীমা নির্ধারণ।\n\n"
        "🎯 আমাদের পরামর্শ\n\n"
        "প্রথমে প্রতিটি বিষয় ভালোভাবে শিখুন। এরপর ডেমো মার্কেটে অনুশীলন করুন। কোনো কৌশল বাস্তবে ব্যবহার করার আগে তার কার্যকারিতা যাচাই করুন।\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👑 {BRAND_NAME}\n"
        "শিখুন • বুঝুন • দক্ষতা বাড়ান"
    ),
    "market_analysis": (
        f"📊 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🔍 মার্কেট অ্যানালাইসিস সেন্টার\n\n"
        "মার্কেট অ্যানালাইসিস হলো প্রাইসের গতিবিধি, ক্যান্ডেলস্টিক, ট্রেন্ড এবং বিভিন্ন গুরুত্বপূর্ণ মার্কেট লেভেল পর্যবেক্ষণ করে বাজার সম্পর্কে ধারণা তৈরি করার প্রক্রিয়া।\n"
        "এখানে আমরা নিয়মিত নিম্নলিখিত বিষয়গুলো নিয়ে আলোচনা করি।\n\n"
        "📈 ১. Trend Analysis\n"
        "• মার্কেটের বর্তমান ট্রেন্ড।\n"
        "• Bullish Trend।\n"
        "• Bearish Trend।\n"
        "• Sideways Market।\n"
        "• Trend পরিবর্তনের সম্ভাব্য লক্ষণ।\n\n"
        "🕯️ ২. Candlestick Analysis\n"
        "• ক্যান্ডেলের গঠন।\n"
        "• ক্যান্ডেলের Body ও Wick।\n"
        "• Buying ও Selling Pressure।\n"
        "• Candle Closing।\n"
        "• গুরুত্বপূর্ণ Candle Pattern।\n\n"
        "📉 ৩. Technical Analysis\n"
        "• Support & Resistance।\n"
        "• Supply & Demand।\n"
        "• Market Structure।\n"
        "• Breakout ও Retest।\n"
        "• Price Action।\n\n"
        "📊 ৪. Indicator Analysis\n"
        "• RSI দিয়ে Momentum পর্যবেক্ষণ।\n"
        "• EMA দিয়ে Trend বোঝা।\n"
        "• MACD দিয়ে Momentum পরিবর্তন পর্যবেক্ষণ।\n"
        "• Bollinger Bands দিয়ে Volatility বোঝা।\n\n"
        "🌍 ৫. Market Conditions\n"
        "• মার্কেটের গতি।\n"
        "• High Volatility।\n"
        "• Low Volatility।\n"
        "• News Impact।\n"
        "• অনিশ্চিত মার্কেট পরিস্থিতি।\n\n"
        "🧠 ৬. Analysis Learning\n"
        "আমাদের আলোচনায় চার্টের উদাহরণ, বিশ্লেষণের কারণ এবং সম্ভাব্য ভুলগুলো ব্যাখ্যা করা হয়।\n\n"
        "⚠️ বিশেষ সতর্কতা\n\n"
        "প্রতিটি মার্কেট অ্যানালাইসিস সম্ভাবনাভিত্তিক। কোনো বিশ্লেষণ ভবিষ্যৎ প্রাইস মুভমেন্ট নিশ্চিত করতে পারে না। অনিশ্চিত পরিস্থিতিতে ট্রেড থেকে বিরত থাকাও একটি গুরুত্বপূর্ণ সিদ্ধান্ত।\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👑 {BRAND_NAME}\n"
        "Market Knowledge • Smart Analysis"
    ),
    "daily_updates": (
        f"📅 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🔔 DAILY COMMUNITY UPDATES\n\n"
        "প্রতিদিনের গুরুত্বপূর্ণ কার্যক্রম ও আপডেট এক জায়গায়।\n"
        "আমাদের কমিউনিটিতে নিয়মিত বিভিন্ন শিক্ষামূলক কার্যক্রম পরিচালিত হয়।\n\n"
        "🌅 ১. Morning Market Update\n"
        "• দিনের মার্কেট পরিস্থিতি।\n"
        "• গুরুত্বপূর্ণ ট্রেন্ড পর্যবেক্ষণ।\n"
        "• সম্ভাব্য গুরুত্বপূর্ণ মার্কেট লেভেল।\n"
        "• দিনের অর্থনৈতিক সংবাদ সম্পর্কে ধারণা।\n\n"
        "📊 ২. Daily Market Observation\n"
        "• মার্কেটের বর্তমান অবস্থা।\n"
        "• চার্ট পর্যবেক্ষণ।\n"
        "• গুরুত্বপূর্ণ প্রাইস মুভমেন্ট।\n"
        "• Volatility সম্পর্কে আলোচনা।\n\n"
        "📚 ৩. Daily Learning Session\n"
        "• প্রতিদিন নতুন ট্রেডিং বিষয়।\n"
        "• Technical Analysis শিক্ষা।\n"
        "• Indicator Explanation।\n"
        "• Trading Psychology।\n"
        "• Risk Management।\n\n"
        "📡 ৪. Live Educational Session\n"
        "• লাইভ চার্ট পর্যবেক্ষণ।\n"
        "• মার্কেট মুভমেন্ট ব্যাখ্যা।\n"
        "• বিশ্লেষণের পদ্ধতি শেখানো।\n"
        "• সদস্যদের প্রশ্নের উত্তর।\n\n"
        "📢 ৫. Important Announcements\n"
        "• কমিউনিটির নতুন ঘোষণা।\n"
        "• বিশেষ শিক্ষামূলক আয়োজন।\n"
        "• সাপোর্ট সংক্রান্ত আপডেট।\n"
        "• প্রয়োজনীয় নোটিশ।\n\n"
        "📌 ৬. Daily Review\n"
        "• দিনের গুরুত্বপূর্ণ শেখার বিষয়।\n"
        "• বিশ্লেষণের ভুল ও সীমাবদ্ধতা।\n"
        "• নতুনদের জন্য পরামর্শ।\n\n"
        "💎 আমাদের লক্ষ্য\n\n"
        "প্রতিদিন নতুন কিছু শেখা, নিজের বিশ্লেষণী দক্ষতা উন্নত করা এবং দায়িত্বশীলভাবে মার্কেট সম্পর্কে জ্ঞান অর্জন করা।\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👑 {BRAND_NAME}\n"
        "Your Daily Trading Learning Hub\n\n"
        "⚠️ আপডেটের সময়সূচি ও কার্যক্রম কমিউনিটির ঘোষণার ওপর নির্ভরশীল।"
    ),
    "community_rules": (
        f"📜 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "👑 COMMUNITY RULES & GUIDELINES\n\n"
        "আমাদের কমিউনিটিকে সুন্দর, নিরাপদ ও শিক্ষাবান্ধব রাখতে প্রত্যেক সদস্যকে নিচের নিয়মগুলো মেনে চলতে হবে।\n\n"
        "১. সম্মানজনক আচরণ\n"
        "• প্রত্যেক সদস্যের সঙ্গে সম্মানজনক আচরণ করুন।\n"
        "• কাউকে অপমান বা হয়রানি করবেন না।\n"
        "• ব্যক্তিগত আক্রমণ থেকে বিরত থাকুন।\n\n"
        "২. স্প্যাম নিষিদ্ধ\n"
        "• অপ্রয়োজনীয় মেসেজ পাঠাবেন না।\n"
        "• বারবার একই মেসেজ পোস্ট করবেন না।\n"
        "• অনুমতি ছাড়া বিজ্ঞাপন প্রচার করবেন না।\n\n"
        "৩. ভুয়া তথ্য নিষিদ্ধ\n"
        "• ভুল মার্কেট তথ্য ছড়াবেন না।\n"
        "• মিথ্যা লাভের দাবি করবেন না।\n"
        "• ভুয়া স্ক্রিনশট বা ফলাফল প্রচার করবেন না।\n\n"
        "৪. ব্যক্তিগত নিরাপত্তা\n"
        "• নিজের পাসওয়ার্ড কাউকে দেবেন না।\n"
        "• OTP বা অ্যাকাউন্টের গোপন তথ্য শেয়ার করবেন না।\n"
        "• সন্দেহজনক লিংক থেকে সতর্ক থাকুন।\n\n"
        "৫. শিক্ষামূলক পরিবেশ বজায় রাখুন\n"
        "• গঠনমূলক আলোচনা করুন।\n"
        "• প্রশ্ন করতে দ্বিধা করবেন না।\n"
        "• অন্যদের শেখার সুযোগকে সম্মান করুন।\n\n"
        "৬. আর্থিক সতর্কতা\n"
        "• কারও কথায় অন্ধভাবে অর্থ বিনিয়োগ করবেন না।\n"
        "• কোনো সিগন্যালকে নিশ্চিত লাভ মনে করবেন না।\n"
        "• নিজের আর্থিক সামর্থ্যের বাইরে ঝুঁকি নেবেন না।\n\n"
        "৭. Admin নির্দেশনা\n"
        "• কমিউনিটির নিয়ম মেনে চলুন।\n"
        "• কোনো সমস্যা হলে Admin-কে জানান।\n"
        "• নিয়ম ভঙ্গ করলে প্রয়োজন অনুযায়ী ব্যবস্থা নেওয়া হতে পারে।\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "❤️ একটি সুন্দর কমিউনিটি গড়ে ওঠে সবার সহযোগিতায়।\n"
        "আমরা চাই প্রত্যেক সদস্য এখানে সম্মান, নিরাপত্তা ও শেখার উপযুক্ত পরিবেশ পান।\n\n"
        f"👑 {BRAND_NAME}\n"
        "Respect • Discipline • Knowledge"
    ),
    "contact_support": (
        f"🎧 {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "💬 WELCOME TO CUSTOMER SUPPORT\n\n"
        f"আপনার যেকোনো প্রশ্ন, সমস্যা অথবা প্রয়োজনীয় সহযোগিতার জন্য {BRAND_NAME} সাপোর্ট বিভাগে স্বাগতম।\n"
        "আমরা চেষ্টা করি প্রত্যেক সদস্যকে যথাযথ তথ্য ও সহযোগিতা প্রদান করতে।\n\n"
        f"📲 অফিসিয়াল সাপোর্ট আইডি: {SUPPORT_ID}\n\n"
        "🛠️ কোন কোন বিষয়ে সাপোর্ট পাবেন?\n\n"
        "১. Account & Community Support\n"
        "• কমিউনিটিতে যোগদান সংক্রান্ত সমস্যা।\n"
        "• সদস্যপদ সম্পর্কিত তথ্য।\n"
        "• গ্রুপের নিয়ম ও কার্যক্রম সম্পর্কে প্রশ্ন।\n\n"
        "২. Trading Education Support\n"
        "• ট্রেডিং শেখার বিষয়ে প্রশ্ন।\n"
        "• Technical Analysis বুঝতে সমস্যা।\n"
        "• Indicator সম্পর্কিত প্রশ্ন।\n"
        "• চার্ট পড়ার বিষয়ে সহযোগিতা।\n\n"
        "৩. Market Analysis Support\n"
        "• মার্কেট বিশ্লেষণ সম্পর্কে প্রশ্ন।\n"
        "• ক্যান্ডেলস্টিক সম্পর্কে জানতে চাওয়া।\n"
        "• বিভিন্ন মার্কেট পরিস্থিতি বুঝতে সাহায্য।\n\n"
        "৪. General Assistance\n"
        "• কমিউনিটির সাধারণ তথ্য।\n"
        "• গুরুত্বপূর্ণ ঘোষণা সম্পর্কে প্রশ্ন।\n"
        "• অন্যান্য প্রয়োজনীয় সহযোগিতা।\n\n"
        f"📩 কীভাবে সাপোর্ট চাইবেন?\n\n"
        f"সরাসরি আমাদের সাপোর্ট আইডি {SUPPORT_ID}-এ যোগাযোগ করুন অথবা আপনার সমস্যাটি পরিষ্কারভাবে লিখুন।\n"
        "প্রয়োজনে সমস্যার স্ক্রিনশট বা সংশ্লিষ্ট তথ্য দিন। তবে কখনোই পাসওয়ার্ড, OTP বা ব্যক্তিগত আর্থিক তথ্য পাঠাবেন না।\n\n"
        "❤️ আমাদের প্রতিশ্রুতি\n\n"
        "আপনার প্রশ্নকে গুরুত্ব দিয়ে যথাসম্ভব পরিষ্কার ও সহায়ক উত্তর দেওয়ার চেষ্টা করা হবে।\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👑 {BRAND_NAME}\n"
        "We're Here to Help You\n\n"
        "📌 সাপোর্টের উত্তর পেতে কিছুটা সময় লাগতে পারে।"
    ),
    "faq": (
        f"❓ {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "📌 FREQUENTLY ASKED QUESTIONS (সাধারণ প্রশ্নোত্তর)\n\n"
        "• নতুন সদস্য কীভাবে শেখা শুরু করবেন?\n"
        "  প্রথমে Trading Guide ও Community Rules পড়ে নিন, এরপর ডেমোতে অনুশীলন করুন।\n\n"
        "• ট্রেডিংয়ের জন্য কোন বিষয়গুলো আগে জানতে হবে?\n"
        "  মার্কেট স্ট্রাকচার, ক্যান্ডেলস্টিক, সাপোর্ট-রেজিস্ট্যান্স এবং রিস্ক ম্যানেজমেন্ট।\n\n"
        "• RSI এবং EMA-এর পার্থক্য কী?\n"
        "  RSI মার্কেটের মোমেন্টাম/ওভারবট-ওভারসোল্ড অবস্থা বোঝায় আর EMA ট্রেন্ডের গতি ও দিক নির্দেশ করে।\n\n"
        "• কোন টাইমফ্রেম কীভাবে বুঝতে হয়?\n"
        "  বড় টাইমফ্রেম সামগ্রিক ট্রেন্ড বোঝায় এবং ছোট টাইমফ্রেম এন্ট্রি/এক্সিট পর্যবেক্ষণে সহায়ক।\n\n"
        "• Demo Practice কেন গুরুত্বপূর্ণ?\n"
        "  আসল পুঁজি ঝুঁকিতে না ফেলে কৌশল ও সাইকোলজি যাচাই করার জন্য ডেমো অপরিহার্য।\n\n"
        "• মার্কেটে কখন ট্রেড না করাই ভালো?\n"
        "  অতিরিক্ত অস্থিরতা, অস্পষ্ট চার্ট বা আবেগতাড়িত অবস্থায় ট্রেড থেকে বিরত থাকা ভালো।\n\n"
        f"• সাপোর্ট পেতে কী করতে হবে?\n"
        f"  আমাদের সাপোর্ট আইডি {SUPPORT_ID} অথবা বটের AI সাপোর্টে মেসেজ পাঠান।\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👑 {BRAND_NAME} • Learn With Knowledge"
    ),
    "risk_safety": (
        f"⚠️ {BRAND_NAME}\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🛡️ RISK & SAFETY (ঝুঁকি ও নিরাপত্তা)\n\n"
        "• Binary Options-এর ঝুঁকি: উচ্চ ঝুঁকিপূর্ণ লেনদেন হওয়ায় দ্রুত ক্ষতি হতে পারে।\n"
        "• অর্থ হারানোর সম্ভাবনা: কোনো বিশ্লেষণ বা সিগন্যাল শতভাগ লাভের নিশ্চয়তা দেয় না।\n"
        "• Demo Account-এর গুরুত্ব: আগে ডেমোতে পর্যাপ্ত অনুশীলন করুন।\n"
        "• অতিরিক্ত ঝুঁকি নেওয়ার বিপদ: বড় অ্যামাউন্ট বা ওভার-ট্রেডিং অ্যাকাউন্টের জন্য বিপজ্জনক।\n"
        "• ভুয়া সিগন্যাল ও প্রতারণা থেকে সতর্কতা: অচেনা বা সন্দেহজনক কারও প্রলোভনে পা দেবেন না।\n"
        f"• আর্থিক সিদ্ধান্তের সতর্কতা: যেকোনো সিদ্ধান্ত নিজের দায়িত্বে ও {BRAND_NAME} সাপোর্ট {SUPPORT_ID} যাচাই করে নিন।\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👑 {BRAND_NAME} • Learn With Knowledge"
    ),
    "ai_support": (
        f"💬 {BRAND_NAME} AI সাপোর্ট চালু আছে!\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"আপনার মনে যা প্রশ্ন আছে সরাসরি নিচে লিখে পাঠান—ট্রেডিং শিক্ষা, মার্কেট বিশ্লেষণ, VIP ACCESS বা যেকোনো বিষয়ে {BRAND_NAME} AI সাপোর্ট আপনাকে সাহায্য করবে।"
    ),
}

SYSTEM_INSTRUCTION = (
    f"তুমি '{BRAND_NAME}' (@{BOT_USERNAME})-এর অফিসিয়াল AI সাপোর্ট বট। "
    f"সবসময় '{BRAND_NAME}'-এর নামেই কথা বলবে, ভদ্র ও সহায়ক ভাষায় উত্তর দেবে। "
    f"সাপোর্ট আইডি: {SUPPORT_ID}, পাবলিক চ্যানেল: {PUBLIC_CHANNEL_LINK}, "
    f"BD অ্যাকাউন্ট লিংক: {BD_ACCOUNT_LINK}, Worldwide লিংক: {WORLDWIDE_ACCOUNT_LINK}, "
    f"VIP নিয়ম: আমাদের লিংক থেকে অ্যাকাউন্ট খুলে ANY AMOUNT DEPOSIT করলেই FREE VIP ACCESS পাওয়া যায়। "
    f"কোনো নিশ্চিত লাভের গ্যারান্টি দেবে না এবং প্রয়োজনে {SUPPORT_ID} উল্লেখ করবে।"
)

# =====================================================================
# ২. Flask ওয়েব সার্ভার ও ২৪/৭ Async Keep-Alive
# =====================================================================
web_app = Flask(__name__)


@web_app.route("/")
def home():
    return f"{BRAND_NAME} (@{BOT_USERNAME}) is ONLINE 24/7 on {RENDER_URL}"


@web_app.route("/health")
def health():
    return "OK", 200


def run_web_server() -> None:
    port = int(os.environ.get("PORT", 10000))
    web_app.run(host="0.0.0.0", port=port, use_reloader=False)


async def keep_alive_loop(context: ContextTypes.DEFAULT_TYPE) -> None:
    ping_url = f"{RENDER_URL}/health"
    try:
        req = urllib.request.Request(ping_url, method="GET")
        with urllib.request.urlopen(req, timeout=15) as resp:
            logging.info(f"[24/7 KEEP-ALIVE] {ping_url} -> {resp.status}")
    except Exception as e:
        logging.warning(f"[24/7 KEEP-ALIVE] {e}")


# =====================================================================
# ৩. Gemini AI রেসপন্স ফাংশন
# =====================================================================
def generate_ai_reply(prompt_text: str) -> str:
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
        with urllib.request.urlopen(req, timeout=20) as resp:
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
            f"📌 আমাদের লিংক থেকে অ্যাকাউন্ট খুলে ANY AMOUNT DEPOSIT করলেই পাচ্ছেন FREE VIP ACCESS ✅\n"
            f"সাপোর্টের জন্য যোগাযোগ করুন: {SUPPORT_ID}"
        )


# =====================================================================
# ৪. বাটন মেনু ও পূর্বের মেসেজ নিশ্চিতভাবে ডিলিট করে নতুন পেজ ওপেন
# =====================================================================
def main_menu_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("💎 VIP ACCESS", callback_data="vip_access")],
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
            InlineKeyboardButton("🎧 Contact Support", callback_data="contact_support"),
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
            InlineKeyboardButton("🌎 Worldwide", url=WORLDWIDE_ACCOUNT_LINK),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def section_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("💎 VIP ACCESS", callback_data="vip_access")],
        [
            InlineKeyboardButton("🎧 Contact Support", callback_data="contact_support"),
            InlineKeyboardButton("💬 AI সাপোর্ট", callback_data="ai_support"),
        ],
        [InlineKeyboardButton("⬅️ Back to Main Menu", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


async def delete_old_panel(
    query, context: ContextTypes.DEFAULT_TYPE, chat_id: int | None
) -> None:
    if query.message and chat_id:
        try:
            await context.bot.delete_message(
                chat_id=chat_id, message_id=query.message.message_id
            )
            return
        except Exception:
            pass
    if query.message:
        try:
            await query.message.delete()
        except Exception:
            pass


async def replace_message_with_view(
    query,
    context: ContextTypes.DEFAULT_TYPE,
    text: str,
    reply_markup: InlineKeyboardMarkup,
) -> None:
    chat_id = query.message.chat.id if query.message else None
    try:
        await query.answer("✨", show_alert=False)
    except Exception:
        pass

    anim_msg = None
    if chat_id:
        try:
            anim_msg = await context.bot.send_message(
                chat_id=chat_id, text="✨ ━━━━━━━━━━━━━━━ ✨"
            )
        except Exception:
            anim_msg = None

    await delete_old_panel(query, context, chat_id)
    await asyncio.sleep(0.15)

    if anim_msg and chat_id:
        try:
            await context.bot.delete_message(
                chat_id=chat_id, message_id=anim_msg.message_id
            )
        except Exception:
            pass

    if chat_id:
        await context.bot.send_message(
            chat_id=chat_id,
            text=text,
            reply_markup=reply_markup,
            disable_web_page_preview=True,
        )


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
    if not query:
        return

    data = query.data

    if data == "main_menu":
        await replace_message_with_view(
            query, context, START_MESSAGE_TEXT, main_menu_keyboard()
        )
    elif data == "vip_access":
        await replace_message_with_view(
            query, context, VIP_ACCESS_CHART_TEXT, section_keyboard()
        )
    elif data in SECTIONS_TEXT:
        await replace_message_with_view(
            query, context, SECTIONS_TEXT[data], section_keyboard()
        )
    else:
        await replace_message_with_view(
            query, context, START_MESSAGE_TEXT, main_menu_keyboard()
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
    logging.info(f"[BOT READY] @{BOT_USERNAME} ({BRAND_NAME}) | Support: {SUPPORT_ID}")

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    if app.job_queue:
        app.job_queue.run_repeating(
            keep_alive_loop, interval=KEEP_ALIVE_INTERVAL, first=20
        )

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
