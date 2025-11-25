import telebot
from telebot import types
import time
from datetime import datetime, timedelta
import threading

API_TOKEN = 'TELEGRAM_BOT_TOKEN'
MODERATORS_USERNAME = 'Moderator'

bot = telebot.TeleBot(API_TOKEN)
@bot.message_handler(commands=['start'])
def start_bot(message):
    bot.reply_to(message, "Привет! Я - бот, предназначенный для модерации и удаления спама, чтобы я мог работать, дай мне права в этом чате")
@bot.message_handler(commands=['chat_id'])
def chatid(message):
    chat_id = message.chat.id
    bot.send_message(message.chat.id, chat_id)
# Настройки
SPAM_LIMIT = 3  
SPAM_TIME_WINDOW = 10  
MUTE_DURATION = 300 
banwords = [
    'хуй', 'пидор', 'пидр', 'хуета', 'хуятина', 'уебок', 'ебанный', 'ебал', 'ебан',
    'мудак', 'долбоеб', 'тварь', 'сука', 'блядь', 'похуй', 'нахуй', 'залупа', 'жопа',
    'гандон', 'шлюха', 'пидорас', 'мудила', 'тупой', 'дурак', 'идиот', 'кретин',
    'засранец', 'мразь', 'скотина', 'ублюдок',
    'пидрец', 'херня', 'говно', 'говнюк', 'жопошник',
    'мандаванец', 'мандавошка', 'похуист',
    'срака', 'сраный','задница','зад','жопа','жопошник','хер','херня','мудак','мудач','мудачка',
    'тварь ебаная','тварь говяная','тварь ублюдочная','ублюдок ебаный','ублюдок говяный',
    'пидарас','пидарасина','пидараска','шалава','шалавка',
    'блядина','блядина ебаная','блядская','блядство','блядство ебаное',
    'еблан','ебланка','ебучий','ебучая','ебучий пиздец',
    'гондон','гондонышко','гондонышка',
    "засранец ебаный","засранец говяный",
    "мудила", "мудозвон", "мудень", "муденька", "мудилкин", "мудилочка",
    "дура", "дура ебаная", "дура говяная",
    "козёл", "козлина", "козлище",
    "скотина", "скотина говяная",
    "урод","уродина",
    "жмот", "жмотья", "ебобо сучара", "сучара", "чмошник", "блят",
    "пизда", "пиздабол", "пиздатый", "пиздуй", "пиздаю", "нахуй", "на хуй",
    "хуесос", "хуеплёт", "хуйню", "хуёво", "хуёвый", "хуёво",
    "соси хуй", "выёбываться", "выёбываешься", "безмамный", "выебан", "сучара", "шлюхи", "шалавы", "шалава", "шлюх", "уеб", "сука", "сучары", "манда"
]
user_messages = {}
muted_users = {}

@bot.message_handler(commands=['unmute', 'размут'])

def unmute_user(message):
    chat_id = message.chat.id
    from_user_id = message.from_user.id
    username = message.reply_to_message.from_user.username
    if not message.reply_to_message:
        bot.reply_to(message, "Команду нужно использовать в ответ на сообщение пользователя, которого хотите размутить.")
        return

    try:
        member = bot.get_chat_member(chat_id, from_user_id)
    except Exception as e:
        bot.reply_to(message, f"Не удалось проверить ваши права: {e}")
        return

    if member.status not in ['administrator', 'creator']:
        bot.reply_to(message, "У вас нет прав для выполнения этой команды.")
        return

    user_to_unmute_id = message.reply_to_message.from_user.id

    # Проверяем, есть ли юзер в муте
    if user_to_unmute_id in muted_users:
        try:
            bot.restrict_chat_member(
                chat_id=chat_id,
                user_id=user_to_unmute_id,
                permissions=telebot.types.ChatPermissions(
                    can_send_messages=True,
                    can_send_media_messages=True,
                    can_send_other_messages=True,
                    can_add_web_page_previews=True
                )
            )
            del muted_users[user_to_unmute_id]
            bot.reply_to(message, f"Мут с пользователя {username} снят.", parse_mode='Markdown')
        except Exception as e:
            bot.reply_to(message, f"Ошибка при снятии мута: {e}")
    else:
        bot.reply_to(message, "Этот пользователь не находится в муте.")

@bot.message_handler(commands=['mute', 'мут'])
def mute_user(message):
    chat_id = message.chat.id
    from_user_id = message.from_user.id
    args = message.text.split()

    if not message.reply_to_message:
        bot.reply_to(message, "Команду нужно использовать в ответ на сообщение пользователя, которого хотите замутить.")
        return

    if len(args) < 2: 
        bot.reply_to(message, "Укажите время мута в минутах. Например: /mute 5")
        return

    try:
        mute_time_minutes = float(args[1]) 
        if mute_time_minutes <= 0:
            raise ValueError()
    except ValueError:
        bot.reply_to(message, "Неверное время мута. Укажите целое число минут, больше нуля.")
        return

    try:
        member = bot.get_chat_member(chat_id, from_user_id) # получаем статус пользователя в этом чате из айди
    except Exception as e:
        bot.reply_to(message, f"Не удалось проверить ваши права: {e}")
        return

    if member.status not in ['administrator', 'creator']:
        bot.reply_to(message, "У вас нет прав для выполнения этой команды.")
        return

    user_to_mute_id = message.reply_to_message.from_user.id

    # Текущее время в секундах + mute_time_minutes * 60
    until_timestamp = float(time.time()) + mute_time_minutes * 60

    try:
        bot.restrict_chat_member(
            chat_id=chat_id,
            user_id=user_to_mute_id,
            permissions=telebot.types.ChatPermissions(
                can_send_messages=False,
                can_send_media_messages=False,
                can_send_other_messages=False,
                can_add_web_page_previews=False
            ),
            until_date=until_timestamp
        )

        # Если используется, обновляем словарь с мутом
        muted_users[user_to_mute_id] = until_timestamp

        username = message.reply_to_message.from_user.username
        user_display = f"@{username}" if username else message.reply_to_message.from_user.first_name

        bot.reply_to(message, f"Пользователь {user_display} успешно замучен на {mute_time_minutes} минут.")
    except Exception as e:
        bot.reply_to(message, f"Не удалось замутить пользователя: {e}")
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    current_time = time.time()

    if user_id in muted_users:
        if current_time < muted_users[user_id]:
            try:
                bot.delete_message(chat_id, message.message_id)
            except Exception as e:
                bot.send_message(f"Ошибка при удалении сообщения:\n {e}")
            return
        else:
            del muted_users[user_id]

    # Инициализация истории сообщений
    if user_id not in user_messages:
        user_messages[user_id] = []

    # Удаляем устаревшие сообщения из истории
    user_messages[user_id] = [ts for ts in user_messages[user_id] if current_time - ts < SPAM_TIME_WINDOW]

    # Добавляем текущее сообщение
    user_messages[user_id].append(current_time)
    message_text_lower = message.text.lower() if message.text else ''
    
    contains_banword = any(bw in message_text_lower for bw in banwords)

    if len(user_messages[user_id]) > SPAM_LIMIT or contains_banword:
        try:
            mute_until = datetime.utcnow() + timedelta(minutes=MUTE_DURATION)
            bot.restrict_chat_member(
                chat_id=chat_id,
                user_id=user_id,
                permissions=telebot.types.ChatPermissions(
                    can_send_messages=False,
                    can_send_media_messages=False,
                    can_send_other_messages=False,
                    can_add_web_page_previews=False
                ),
                until_date=int(mute_until.timestamp())
            )
            muted_users[user_id] = time.time() + MUTE_DURATION

            username_link = f'<a href="tg://user?id={user_id}">{message.from_user.first_name}</a>'
            text_message = (
                f"🚨 Нарушение от {username_link}\n"
                f"Сообщение: \"{message.text}\"\n"
                f"Причина: Спам или нецензурная лексика.\n"
                f"@{MODERATORS_USERNAME}"
            )

            bot.send_message(message.chat.id, text_message, parse_mode='HTML')
            bot.delete_message(chat_id, message.message_id)
        except Exception as e:
            print(f"Ошибка при муте или уведомлении: {e}")
        return

def unmute_expired():
    while True:
        now = time.time()
        # Перебираем все чаты
        for chat_id in list(muted_users.keys()):
            for user_id in list(muted_users[chat_id].keys()):
                unmute_time = muted_users[chat_id][user_id]
                if unmute_time <= now:
                    try:
                        bot.restrict_chat_member(
                            chat_id,
                            user_id,
                            permissions=types.ChatPermissions(
                                can_send_messages=True,
                                can_send_media_messages=True,
                                can_send_other_messages=True,
                                can_add_web_page_previews=True
                            )
                        )
                        del muted_users[chat_id][user_id]
                        bot.send_message(chat_id, f"Пользователь {user_id} автоматически размучен.")
                        if not muted_users[chat_id]:
                            del muted_users[chat_id]
                    except Exception as e:
                        print(f"Ошибка при размуте в чате {chat_id} для пользователя {user_id}: {e}")
        time.sleep(10)

# И запуск в основном блоке:
threading.Thread(target=unmute_expired).start()

# Запускаем поток для автоматической разблокировки
threading.Thread(target=unmute_expired, daemon=True).start()
if __name__ == '__main__':
    bot.infinity_polling()
    print(" Модератор активирован O")