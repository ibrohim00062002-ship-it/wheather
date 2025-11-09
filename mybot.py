import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)
from dotenv import load_dotenv
    

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

if not BOT_TOKEN or not WEATHER_API_KEY:
    raise ValueError("⚠️ .env fayldan token yoki API kalit topilmadi!")

BASE_URL = "https://api.openweathermap.org/data/2.5/"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "🌤 Assalomu alaykum!\n\nAndijon viloyati bo'yicha tumaningizni tanlang 👇"
    keyboard = [
        [InlineKeyboardButton(tuman, callback_data=f"tuman_{tuman.replace(' ', '_').replace('\'', '')}")]
        for tuman in TUMANLAR
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(text, reply_markup=reply_markup)

TUMANLAR = [
    "Andijon",
    "Asaka",
    "Baliqchi",
    "Bo'z",
    "Buloqboshi",
    "Izboskan",
    "Jalaquduq",
    "Marhamat",
    "Oltinko'l",
    "Paxtaobod",
    "Qo'rg'ontepa",
    "Shahrixon",
    "Ulug'nor",
    "Xo'jaobod",
]

def get_weather(city, period="today"):
    if period == "today":
        url = f"{BASE_URL}weather?q={city},UZ&appid={WEATHER_API_KEY}&units=metric&lang=uz"
        data = requests.get(url).json()
        desc = data["weather"][0]["description"].capitalize()
        temp = data["main"]["temp"]
        feels = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        return f"☀️ {city} bugungi ob-havo:\n\n{desc}\n🌡 Harorat: {temp}°C\n🤔 His qilinadi: {feels}°C\n💧 Namlik: {humidity}%"

    elif period == "tomorrow" or period == "week":
        url = f"{BASE_URL}forecast?q={city},UZ&appid={WEATHER_API_KEY}&units=metric&lang=uz"
        data = requests.get(url).json()
        list_data = data["list"]

        if period == "tomorrow":
            tomorrow_data = list_data[8]
            desc = tomorrow_data["weather"][0]["description"].capitalize()
            temp = tomorrow_data["main"]["temp"]
            return f"🌦 Ertangi ob-havo ({city}):\n\n{desc}\n🌡 Harorat: {temp}°C"

        else:
            text = f"📅 {city} haftalik ob-havo:\n\n"
            for i in range(0, 40, 8):
                day = list_data[i]
                desc = day["weather"][0]["description"].capitalize()
                temp = day["main"]["temp"]
                text += f"🌤 {desc} | {temp}°C\n"
            return text


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    await query.answer()


    if data.startswith("tuman_"):
        tuman = data.replace("tuman_", "").replace("_", " ")
        context.user_data["tuman"] = tuman

        text = f"📍 Siz tanladingiz: *{tuman}*\n\nQuyidagi ob-havo turini tanlang 👇"
        keyboard = [
            [InlineKeyboardButton("☀️ Bugungi", callback_data="today")],
            [InlineKeyboardButton("🌦 Ertangi", callback_data="tomorrow")],
            [InlineKeyboardButton("📅 Haftalik", callback_data="week")],
            [InlineKeyboardButton("🔙 Orqaga", callback_data="back")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            text, reply_markup=reply_markup, parse_mode="Markdown"
        )


    elif data in ["today", "tomorrow", "week"]:
        tuman = context.user_data.get("tuman", "Andijon")
        weather_text = get_weather(tuman, data)

        keyboard = [
            [InlineKeyboardButton("🔙 Orqaga", callback_data=f"tuman_{tuman.replace(' ', '_').replace('\'', '')}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(weather_text, reply_markup=reply_markup)

    elif data == "back":
        text = "🏙 Tumaningizni tanlang 👇"
        keyboard = [
            [InlineKeyboardButton(tuman, callback_data=f"tuman_{tuman.replace(' ', '_').replace('\'', '')}")]
            for tuman in TUMANLAR
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup)



if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("🤖 Bot ishga tushdi...")
    app.run_polling()
