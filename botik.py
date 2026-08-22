import asyncio
import time
import os
import threading
from flask import Flask
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters import Command

# Веб-сервер для утримання бота живим на Render
app = Flask(__name__)

@app.route('/')
def home():
    return "Бот працює 24/7!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

# Токен твого бота
TOKEN = '8669777339:AAHwjQtsvgKlEDveqfhzIxC8bq_Ev_Hj-tI'

bot = Bot(token=TOKEN)
dp = Dispatcher()

# База користувачів
users = {}

@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer("зайдіть в міні застосунок і оберіть статус")

@dp.message(Command("free24"))
async def cmd_free24(message: Message):
    text = (
        "цей тестовий режим буде працювати 24 години\n"
        "команди:\n"
        "/start24: активує доступ на 24 години.\n"
        "/stop: вимикає спам для користувача.\n"
        "/status: перевіряє, скільки часу залишилося до кінця доступу."
    )
    await message.answer(text)

@dp.message(F.photo)
async def handle_photo(message: Message):
    text = (
        "підписка на місяць активована\n"
        "команди:\n"
        "/start50: активує безлімітний доступ.\n"
        "/stop: вимикає спам для користувача.\n"
        "/status: перевіряє, скільки часу залишилося до кінця доступу."
    )
    await message.answer(text)

@dp.message(F.text == '/start24')
async def start24(message: Message):
    user_id = message.from_user.id
    users[user_id] = {"text": "", "expiry": time.time() + 86400, "is_unlimited": False}
    await message.answer("✅ Пробний період 24 години активовано!")

@dp.message(F.text == '/start50')
async def start50(message: Message):
    user_id = message.from_user.id
    users[user_id] = {"text": "", "expiry": float('inf'), "is_unlimited": True}
    await message.answer("✅ Безлімітний доступ активовано!")

@dp.message(F.text.startswith('/set '))
async def set_text(message: Message):
    user_id = message.from_user.id
    if user_id not in users or time.time() > users[user_id]["expiry"]:
        await message.answer("❌ У тебе немає доступу або час пробного періоду вийшов.")
        return
    text = message.text.replace('/set ', '', 1)
    users[user_id]["text"] = text
    await message.answer(f"✅ Текст збережено: {text}")

@dp.message(F.text == '/stop')
async def stop_spam(message: Message):
    user_id = message.from_user.id
    if user_id in users:
        users[user_id]["text"] = ""
        await message.answer("🛑 Зупинено.")

@dp.message(F.text == '/status')
async def status(message: Message):
    user_id = message.from_user.id
    if user_id not in users or time.time() > users[user_id]["expiry"]:
        await message.answer("❌ Доступу немає або час вийшов.")
    else:
        st = "Безліміт" if users[user_id]["is_unlimited"] else "24 години"
        await message.answer(f"📊 Статус: {st}\nЗбережений текст: {users[user_id]['text']}")

async def main():
    threading.Thread(target=run_web, daemon=True).start()
    print("🚀 Бот і веб-сервер запущено 24/7!")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())