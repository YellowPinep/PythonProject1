# позволяет боту одновременно обрабатывать несколько событий
import asyncio

# для генерации случайных чисел
import random

# для вывода информационных сообщений и ошибок в консоль
import logging

# Bot — для взаимодействия с API Telegram
# Dispatcher — для обработки входящих сообщений
# types — для работы с типами сообщений Message и т.д.
from aiogram import Bot, Dispatcher, types
# Command — фильтр, который реагирует на команды вида /start, /stop.
from aiogram.filters import Command

# будут показываться информационные сообщения, включая ошибки и предупреждения
logging.basicConfig(level=logging.INFO)

TOKEN = "8947584829:AAHERJLcYol5YRzzVlVYPbSAxKbV08xZnI8"

# передаем боту токен
bot = Bot(token=TOKEN)

# создаём диспетчер, т.к. в aiogram 3.x не принимает бота в конструкторе,
# бот будет передан позже при запуске polling
dp = Dispatcher()

# Словарь для хранения активных игр. Ключ — идентификатор чата (chat_id),
# значение — словарь с загаданным числом и флагом активности.
user_games = {}

# Хендлер (обработчик) команды /start.
# @dp.message(Command("start")) говорит, что функция будет вызвана, когда пользователь отправит команду /start.
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    # получаем идентификатор чата, откуда пришло сообщение.
    chat_id = message.chat.id

    secret = random.randint(1, 100)

    # сохраняем информацию об игре для этого пользователя: загаданное число и активный статус
    user_games[chat_id] = {'number': secret, 'active': True}

    # отвечаем пользователю приветственным сообщением
    # await — ключевое слово для вызова асинхронной функции
    await message.answer(
        "Я загадал число от 1 до 100.\nПопробуй угадать!",
    )

# Хендлер команды /stop.
@dp.message(Command("stop"))
async def cmd_stop(message: types.Message):
    chat_id = message.chat.id

    # Проверяем, есть ли активная игра у этого пользователя
    if chat_id in user_games:
        # Удаляем запись об игре
        del user_games[chat_id]
        # Отвечаем, что игра остановлена
        await message.answer("Игра остановлена. Для новой игры напиши /start",
                             reply_markup=types.ReplyKeyboardRemove())
    else:
        # Если игры не было, сообщаем об этом
        await message.answer("Нет активной игры. Напиши /start")

# Хендлер для текстовых сообщений, которые являются целыми числами.
# lambda message: message.text and message.text.isdigit() — фильтр,
# который пропускает только те сообщения, где текст не пустой и состоит из цифр.
@dp.message(lambda message: message.text and message.text.isdigit())
async def handle_number(message: types.Message):
    # Дополнительная проверка на случай, если фильтр пропустил None.
    if not message.text:
        return

    chat_id = message.chat.id

    # Проверяем, что игра существует и активна.
    if chat_id not in user_games or not user_games[chat_id]['active']:
        await message.reply("Нет активной игры. Начните с /start")
        return

    # Преобразуем текст сообщения в целое число.
    guess = int(message.text)

    # Получаем загаданное число из словаря.
    secret = user_games[chat_id]['number']

    # Сравниваем догадку с загаданным числом и даём подсказку.
    if guess < secret:
        await message.reply("Загаданное число БОЛЬШЕ. Попробуй ещё.")
    elif guess > secret:
        await message.reply("Загаданное число МЕНЬШЕ. Попробуй ещё.")
    else:
        # Если угадал — поздравляем и завершаем игру (удаляем запись)
        await message.reply(f"Поздравляю! Ты угадал число {secret}!\nЧтобы сыграть ещё, нажми /start")
        del user_games[chat_id]

# Асинхронная функция main() — точка входа для запуска бота.
async def main():
    # Удаляем вебхук (чтобы не было конфликта с polling-режимом).
    # отбрасывает обновления, которые пришли во время остановки бота.
    await bot.delete_webhook(drop_pending_updates=True)

    # Запускаем процесс polling — бот начинает опрашивать сервер Telegram
    # на наличие новых сообщений, передаём экземпляр бота
    await dp.start_polling(bot)

print("Матвеев Нил Юрьевич\nИВТ-253\nВариант 2")

# Если этот файл запущен как основная программа (а не импортирован как модуль),
# то запускаем асинхронную функцию main().
if __name__ == '__main__':
    asyncio.run(main())