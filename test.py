import telebot
import logging
import os
from random import choice

MAX_TASK_LENGTH = 500
MIN_TASK_LENGTH = 3
DATE_FORMAT = "ДД.ММ.ГГГГ"

bot = telebot.TeleBot(os.environ.get("TELEGA_TOKEN"))

# bot.infinity_polling()

RANDOM_TASKS = ['Написать Гвидо письмо', 'Выучить Python', 'Записаться на курс в Нетологию',
                'Посмотреть 4 сезон Рик и Морти']

todos = dict()

HELP = '''
Список доступных команд:
* print  - напечатать все задачи на заданную дату
* all  - напечатать все задачи
* add - добавить задачу
* random - добавить на сегодня случайную задачу
* help - Напечатать help
'''

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def add_todo(date, task):
    date = date.lower()
    if todos.get(date) is not None:
        todos[date].append(task)
    else:
        todos[date] = [task]


@bot.message_handler(commands=['help'])
def help_info(message):
    bot.send_message(message.chat.id, HELP)


@bot.message_handler(commands=['random'])
def random(message):
    task = choice(RANDOM_TASKS)
    add_todo('сегодня', task)
    bot.send_message(message.chat.id, f'✅ Задача {task} добавлена на сегодня')


@bot.message_handler(commands=['add'])
def add(message):
    try:
        parts = message.text.split(maxsplit=2)

        if len(parts) < 3:
            bot.send_message(message.chat.id, f'❌ Сообщение должно состоять из команды, даты и задачи!')

        _, date_str, task_description = parts
        task_description = task_description.strip()

        if not check_task_valid(message.chat.id, task_description):
            return

        if not is_valid_date(date_str):
            bot.send_message(message.chat.id, f'❌ Неверный формат даты: {date_str}. Используйте {DATE_FORMAT}')
            return

        add_todo(date_str, task_description)
        bot.send_message(message.chat.id, f'✅ Задача "{task_description}" добавлена на {date_str}')

    except Exception as e:
        logger.error(f"Ошибка в add: {e}")
        bot.send_message(message.chat.id, '❌ Произошла ошибка при добавлении задачи')


@bot.message_handler(commands=['print'])
def print_(message):
    try:
        _, tail = message.text.split(' ', maxsplit=1)
        dates = tail.split()
        for date in dates:
            if date in todos:
                tasks = ''
                for task in todos[date]:
                    tasks += f'[{date}] {task}\n'
            else:
                tasks = 'Такой даты нет'
            bot.send_message(message.chat.id, tasks)
    except Exception as e:
        logger.error(f"Ошибка в add: {e}")
        bot.send_message(message.chat.id, '❌ Произошла ошибка при добавлении задачи')


@bot.message_handler(commands=['all'])
def print_all(message):
    for date in todos.keys():
        bot.send_message(message.chat.id, f'[{date}] {todos.__getitem__(date)}')


def check_task_valid(chat_id, task):
    if MIN_TASK_LENGTH > len(task):
        bot.send_message(chat_id, f'❌ В задаче {task} меньше {MIN_TASK_LENGTH} символов')
        return False
    elif MAX_TASK_LENGTH < len(task):
        bot.send_message(chat_id, f'❌ В задаче {task} больше {MAX_TASK_LENGTH} символов')
        return False
    else:
        return True


def is_valid_date(date_str):
    try:
        if len(date_str) != 10 or date_str[2] != '.' or date_str[5] != '.':
            return False

        day, month, year = map(int, date_str.split('.'))

        # Базовая проверка корректности даты
        if not (1 <= month <= 12 and 1 <= day <= 31 and year >= 2020):
            return False

        return True
    except (ValueError, IndexError):
        return False


bot.polling(none_stop=True)
