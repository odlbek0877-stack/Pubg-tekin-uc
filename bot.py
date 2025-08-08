import sqlite3
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.executor import start_polling
import os

BOT_TOKEN = "8303669813:AAFO6uHdNkihDKmauOexACXw1QFxGXWcy4U"
UC_PER_REFERRAL = 3
MIN_UC = 60
MAX_UC = 660

conn = sqlite3.connect("users.db")
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, invited_by INTEGER, uc INTEGER DEFAULT 0)")
conn.commit()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

def get_referral_link(user_id, bot_username):
    return f"https://t.me/{bot_username}?start={user_id}"

@dp.message_handler(commands=['start'])
async def start_handler(message: types.Message):
    user_id = message.from_user.id
    args = message.get_args()
    cur.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    if not cur.fetchone():
        invited_by = int(args) if args.isdigit() else None
        cur.execute("INSERT INTO users (user_id, invited_by) VALUES (?, ?)", (user_id, invited_by))
        conn.commit()
        if invited_by:
            cur.execute("UPDATE users SET uc = uc + ? WHERE user_id = ?", (UC_PER_REFERRAL, invited_by))
            conn.commit()
    bot_username = (await bot.get_me()).username
    text = (
        "👋 Salom!\n\n"
        f"Biz PUBG MOBILE UC taqdim qilamiz.\n\n"
        f"🎁 Minimal: {MIN_UC} UC\n"
        f"🎁 Maksimal: {MAX_UC} UC\n\n"
        "Do‘stlaringizni taklif qiling va har biri uchun 3 UC oling.\n"
        "👇 Referal link olish uchun tugmani bosing:"
    )
    keyboard = InlineKeyboardMarkup().add(
        InlineKeyboardButton("📨 Referal linkim", callback_data="get_referral")
    )
    await message.answer(text, reply_markup=keyboard)

@dp.callback_query_handler(lambda c: c.data == "get_referral")
async def referral_callback(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    bot_username = (await bot.get_me()).username
    referral_link = get_referral_link(user_id, bot_username)
    await bot.answer_callback_query(callback_query.id)
    await bot.send_message(user_id, f"📨 Sizning referal linkingiz:\n{referral_link}")

@dp.message_handler(commands=['balance'])
async def balance_handler(message: types.Message):
    user_id = message.from_user.id
    cur.execute("SELECT uc FROM users WHERE user_id=?", (user_id,))
    result = cur.fetchone()
    uc = result[0] if result else 0
    await message.answer(f"💰 Sizda {uc} UC bor.")

if __name__ == '__main__':
    start_polling(dp, skip_updates=True)