import telebot
from telebot.types import ReplyKeyboardMarkup
import json
import random
import string
from datetime import datetime, timedelta
import os

TOKEN = "8771768560:AAGYuuW5S9XV4o3DCsjFG6gX88vWvCi95eI"
ADMIN_ID = 5585434832

bot = telebot.TeleBot(TOKEN)

DB_FILE = "keys.json"

if not os.path.exists(DB_FILE):
    with open(DB_FILE, "w") as f:
        json.dump({}, f)


def load_keys():
    with open(DB_FILE, "r") as f:
        return json.load(f)


def save_keys(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)


def generate_key():
    p1 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    p2 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"IOS-SONU-FF-{p1}-{p2}"


selected_duration = {}


# ================= MAIN MENU =================

main_markup = ReplyKeyboardMarkup(resize_keyboard=True)

main_markup.row("⭐ CREATE KEY")
main_markup.row("🔍 CHECK KEY", "♻ RESET KEY")
main_markup.row("🗑 DELETE KEY", "📊 ALL KEYS")


# ================= BACK MENU =================

back_markup = ReplyKeyboardMarkup(resize_keyboard=True)
back_markup.row("⬅ BACK")


# ================= START =================

@bot.message_handler(commands=['start'])
def start(message):

    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "❌ ACCESS DENIED")
        return

    text = """
╔════════════════════╗
   🔥 IOS SONU FF 🔥
╚════════════════════╝

👑 PREMIUM RESELLER PANEL

⚡ FAST • SECURE • VIP

🛒 OWNER:
@SONUSELLOR11

━━━━━━━━━━━━━━━━━━━

✅ CREATE VIP KEYS
✅ DEVICE LIMIT SYSTEM
✅ RESET & DELETE KEYS
✅ PREMIUM ACCESS CONTROL
✅ FULL AUTO SYSTEM

━━━━━━━━━━━━━━━━━━━

🔥 WELCOME RESELLER
"""

    bot.send_message(
        message.chat.id,
        text,
        reply_markup=main_markup
    )


# ================= BACK =================

@bot.message_handler(func=lambda m: m.text == "⬅ BACK")
def back_home(message):

    bot.send_message(
        message.chat.id,
        "🏠 MAIN MENU",
        reply_markup=main_markup
    )


# ================= CREATE KEY =================

@bot.message_handler(func=lambda m: m.text == "⭐ CREATE KEY")
def create_key_menu(message):

    markup = ReplyKeyboardMarkup(resize_keyboard=True)

    markup.row("1 HOUR", "1 DAY")
    markup.row("7 DAYS", "15 DAYS")
    markup.row("30 DAYS")
    markup.row("⬅ BACK")

    bot.send_message(
        message.chat.id,
        """
╔════════════════╗
   ⏰ SELECT PLAN
╚════════════════╝
""",
        reply_markup=markup
    )


# ================= SELECT DURATION =================

@bot.message_handler(func=lambda m: m.text in [
    "1 HOUR",
    "1 DAY",
    "7 DAYS",
    "15 DAYS",
    "30 DAYS"
])
def select_device(message):

    selected_duration[message.chat.id] = message.text

    markup = ReplyKeyboardMarkup(resize_keyboard=True)

    markup.row("1 DEVICE")
    markup.row("2 DEVICES")
    markup.row("UNLIMITED")
    markup.row("⬅ BACK")

    bot.send_message(
        message.chat.id,
        """
╔════════════════════╗
   📱 DEVICE LIMIT
╚════════════════════╝
""",
        reply_markup=markup
    )


# ================= CREATE FINAL KEY =================

@bot.message_handler(func=lambda m: m.text in [
    "1 DEVICE",
    "2 DEVICES",
    "UNLIMITED"
])
def create_key(message):

    duration = selected_duration.get(message.chat.id)

    data = load_keys()

    key = generate_key()

    now = datetime.now()

    if duration == "1 HOUR":
        expiry = now + timedelta(hours=1)

    elif duration == "1 DAY":
        expiry = now + timedelta(days=1)

    elif duration == "7 DAYS":
        expiry = now + timedelta(days=7)

    elif duration == "15 DAYS":
        expiry = now + timedelta(days=15)

    else:
        expiry = now + timedelta(days=30)

    data[key] = {
        "created": str(now),
        "expiry": str(expiry),
        "status": "active",
        "device_limit": message.text,
        "used_devices": []
    }

    save_keys(data)

    bot.send_message(
        message.chat.id,
        f"""
╔════════════════════╗
   🔥 PREMIUM KEY 🔥
╚════════════════════╝

🔑 KEY:
{key}

━━━━━━━━━━━━━━━━━━━

⏰ EXPIRY:
{expiry}

📱 DEVICE:
{message.text}

📌 STATUS:
ACTIVE

👑 PANEL:
IOS SONU FF

━━━━━━━━━━━━━━━━━━━

✅ KEY CREATED SUCCESSFULLY
""",
        reply_markup=main_markup
    )


# ================= CHECK KEY =================

@bot.message_handler(func=lambda m: m.text == "🔍 CHECK KEY")
def ask_check(message):

    msg = bot.send_message(
        message.chat.id,
        """
🔍 SEND KEY TO CHECK
""",
        reply_markup=back_markup
    )

    bot.register_next_step_handler(msg, check_key)


def check_key(message):

    if message.text == "⬅ BACK":
        back_home(message)
        return

    data = load_keys()

    key = message.text.strip()

    if key not in data:

        bot.reply_to(
            message,
            "❌ INVALID KEY",
            reply_markup=main_markup
        )
        return

    info = data[key]

    bot.reply_to(
        message,
        f"""
╔════════════════╗
   ✅ KEY FOUND
╚════════════════╝

🔑 KEY:
{key}

━━━━━━━━━━━━━━━━━━━

📌 STATUS:
{info['status']}

📱 DEVICE LIMIT:
{info['device_limit']}

⏰ EXPIRY:
{info['expiry']}

━━━━━━━━━━━━━━━━━━━

👑 IOS SONU FF
""",
        reply_markup=main_markup
    )


# ================= DELETE KEY =================

@bot.message_handler(func=lambda m: m.text == "🗑 DELETE KEY")
def ask_delete(message):

    msg = bot.send_message(
        message.chat.id,
        """
🗑 SEND KEY TO DELETE
""",
        reply_markup=back_markup
    )

    bot.register_next_step_handler(msg, delete_key)


def delete_key(message):

    if message.text == "⬅ BACK":
        back_home(message)
        return

    data = load_keys()

    key = message.text.strip()

    if key in data:

        del data[key]

        save_keys(data)

        bot.reply_to(
            message,
            "✅ KEY DELETED SUCCESSFULLY",
            reply_markup=main_markup
        )

    else:

        bot.reply_to(
            message,
            "❌ KEY NOT FOUND",
            reply_markup=main_markup
        )


# ================= RESET KEY =================

@bot.message_handler(func=lambda m: m.text == "♻ RESET KEY")
def ask_reset(message):

    msg = bot.send_message(
        message.chat.id,
        """
♻ SEND KEY TO RESET
""",
        reply_markup=back_markup
    )

    bot.register_next_step_handler(msg, reset_key)


def reset_key(message):

    if message.text == "⬅ BACK":
        back_home(message)
        return

    data = load_keys()

    key = message.text.strip()

    if key not in data:

        bot.reply_to(
            message,
            "❌ KEY NOT FOUND",
            reply_markup=main_markup
        )
        return

    data[key]["status"] = "active"

    save_keys(data)

    bot.reply_to(
        message,
        "✅ KEY RESET COMPLETE",
        reply_markup=main_markup
    )


# ================= ALL KEYS =================

@bot.message_handler(func=lambda m: m.text == "📊 ALL KEYS")
def all_keys(message):

    data = load_keys()

    if not data:

        bot.send_message(
            message.chat.id,
            "❌ NO KEYS FOUND",
            reply_markup=main_markup
        )
        return

    text = "📊 ALL CREATED KEYS\n\n"

    for key, info in data.items():

        text += f"""
🔑 {key}

📱 {info['device_limit']}
📌 {info['status']}

━━━━━━━━━━━━━━
"""

    bot.send_message(
        message.chat.id,
        text,
        reply_markup=main_markup
    )


print("🔥 IOS SONU FF PREMIUM BOT RUNNING...")

bot.infinity_polling()
