import asyncio
import os

from aiogram import Bot
from django.core.management.base import BaseCommand, CommandError

from games.telegram_bot import dp
from games.telegram_views import WEBHOOK_PATH, get_webhook_secret


class Command(BaseCommand):
    help = "Register the Telegram bot webhook for the current Render service."

    def handle(self, *args, **options):
        token = os.getenv("BOT_TOKEN")
        base_url = os.getenv("RENDER_EXTERNAL_URL", "").rstrip("/")
        secret = get_webhook_secret()
        if not token or not secret or not base_url:
            raise CommandError(
                "BOT_TOKEN, BOT_WEBHOOK_SECRET and RENDER_EXTERNAL_URL are required."
            )

        async def register_webhook():
            bot = Bot(token=token)
            try:
                await bot.set_webhook(
                    url=f"{base_url}{WEBHOOK_PATH}",
                    secret_token=secret,
                    allowed_updates=dp.resolve_used_update_types(),
                )
            finally:
                await bot.session.close()

        asyncio.run(register_webhook())
        self.stdout.write(self.style.SUCCESS("Telegram webhook registered."))