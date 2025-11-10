import telebot
from telebot import types
import notifications
import messages
from db import Database
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta

bot = telebot.TeleBot("8206325012:AAFuDd63R24E4ZEYPhLstpektP-zgAr53Y8")
db = Database("database.db")

scheduler = BackgroundScheduler()
scheduler.start()


@bot.callback_query_handler(func=lambda call: True)
def callback_worker(call):
    if call.data == "download_button":
        bot.send_document(
            call.message.chat.id,
            open(r"Примавера_преза.pptx", "rb"),
            reply_markup=None,
        )


@bot.message_handler(content_types=["contact"])
def handle_contact(message):
    markup = types.InlineKeyboardMarkup()
    download_button = types.InlineKeyboardButton(
        "Скачать презентацию", callback_data="download_button"
    )
    markup.add(download_button)
    bot.send_message(
        message.chat.id,
        messages.PRESENTATION_TEXT,
        reply_markup=markup,
    )
    db.delete_user(message.chat.id)
    scheduler.remove_job(f"user_{message.chat.id}")


@bot.message_handler(content_types=["text"])
def get_text_messages(message):

    if message.text == "/start":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn1 = types.KeyboardButton("Запустить")
        markup.add(btn1)

        bot.send_photo(
            message.chat.id,
            photo=open(r"Примавера.jpg", "rb"),
            caption=messages.GREETING_TEXT,
            reply_markup=markup,
        )

    elif message.text == "Запустить":
        knopka(message)

    elif message.text == "О проекте":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn2 = types.KeyboardButton("Вернуться обратно")
        markup.add(btn2)
        bot.send_message(
            message.chat.id,
            messages.ABOUT_PROJECT,
            reply_markup=markup,
        )

    elif message.text == "Вернуться обратно":
        knopka(message)

    elif message.text == "Впечатляющий премиум":
        bot.send_message(
            message.chat.id,
            messages.PREMIUM,
            reply_markup=get_endkeyboard(),
        )

    elif message.text == "Авторская коллекция":
        bot.send_message(
            message.chat.id,
            messages.COLLECTION,
            reply_markup=get_endkeyboard(),
        )

    elif message.text == "Редкие форматы":
        bot.send_message(
            message.chat.id,
            messages.FORMATS,
            reply_markup=get_endkeyboard(),
        )

    elif message.text == "Выбрать другую подборку":
        knopka(message)

    elif message.text == "Связаться":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn3 = types.KeyboardButton("Поделиться контактом", request_contact=True)
        btn4 = types.KeyboardButton("Вернуться обратно")
        markup.add(btn3, btn4)
        bot.send_message(
            message.chat.id,
            messages.CALL_TO_ACTION,
            reply_markup=markup,
        )
        schedule_next_reminder(message.chat.id)


def knopka(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton("О проекте")
    btn2 = types.KeyboardButton("Впечатляющий премиум")
    btn3 = types.KeyboardButton("Авторская коллекция")
    btn4 = types.KeyboardButton("Редкие форматы")
    markup.add(btn1, btn2, btn3, btn4)
    bot.send_message(
        message.chat.id, "Выберите интересующий пункт меню", reply_markup=markup
    )


def get_endkeyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    cont = types.KeyboardButton("Связаться")
    back = types.KeyboardButton("Выбрать другую подборку")
    markup.add(back, cont)
    return markup


def schedule_next_reminder(user_id):
    if not db.user_exists(user_id):
        db.add_user(user_id)
    count = db.get_count(user_id)
    interval = get_seconds_interval_by_count(count)
    run_date = datetime.now() + timedelta(seconds=interval)
    scheduler.add_job(
        send_reminder,
        "date",
        run_date=run_date,
        args=[user_id],
        id=f"user_{user_id}",
        replace_existing=True,
        misfire_grace_time=None,
    )


def get_seconds_interval_by_count(count):
    if count == 0:
        return 5
    if count == 1:
        return 10
    return 15


def send_reminder(user_id):
    reminder_index = db.get_reminder_index(user_id)
    if reminder_index is None:
        return

    # Отправляем текущее напоминание
    bot.send_message(user_id, notifications.notificatyions[reminder_index])
    bot.send_message(user_id, messages.CALL_TO_ACTION)

    # Обновляем индекс (по кругу от 0 до 11)
    db.update_reminder_index(user_id)
    db.update_count(user_id)
    # Планируем следующее напоминание
    schedule_next_reminder(user_id)


print("я запустился")
bot.infinity_polling(timeout=10, long_polling_timeout=5)
