from asgiref.sync import sync_to_async
from aiogram import Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from .models import Game

dp = Dispatcher()


@sync_to_async
def get_games(search_term=""):
    games = Game.objects.all()
    if search_term:
        games = games.filter(title__icontains=search_term)
    return list(
        games.order_by("-rating", "title")
        .values("title", "genre", "rating", "released")[:5]
    )


def format_games(games):
    if not games:
        return "Игры не найдены. Попробуй /games или /search название."

    lines = []
    for index, game in enumerate(games, start=1):
        released = f", {game['released']} г." if game["released"] else ""
        lines.append(
            f"{index}. {game['title']} — {game['rating']}/10"
            f" ({game['genre']}{released})"
        )
    return "\n".join(lines)


@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Привет! Я бот каталога видеоигр.\n"
        "Команды: /games — популярные игры, /search название — поиск."
    )


@dp.message(Command("help"))
async def help_handler(message: Message):
    await message.answer(
        "Команды:\n"
        "/start — приветствие\n"
        "/games — показать до пяти игр с высоким рейтингом\n"
        "/search название — найти игру по названию"
    )


@dp.message(Command("games"))
async def games_handler(message: Message):
    await message.answer(format_games(await get_games()))


@dp.message(Command("search"))
async def search_handler(message: Message):
    _, _, search_term = (message.text or "").partition(" ")
    search_term = search_term.strip()
    if not search_term:
        await message.answer("Напиши запрос после команды, например: /search portal")
        return

    await message.answer(format_games(await get_games(search_term)))