import hashlib
import hmac
import json
import logging
import os

from aiogram import Bot
from aiogram.types import Update
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .telegram_bot import dp

logger = logging.getLogger(__name__)
WEBHOOK_PATH = "/telegram/webhook/"


def get_webhook_secret():
    configured_secret = os.getenv("BOT_WEBHOOK_SECRET", "")
    if not configured_secret:
        return ""
    return hashlib.sha256(configured_secret.encode("utf-8")).hexdigest()


@csrf_exempt
@require_POST
async def telegram_webhook(request):
    token = os.getenv("BOT_TOKEN")
    webhook_secret = get_webhook_secret()
    if not token or not webhook_secret:
        logger.error("Telegram webhook is missing BOT_TOKEN or BOT_WEBHOOK_SECRET")
        return HttpResponse(status=503)

    received_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not hmac.compare_digest(received_secret, webhook_secret):
        return HttpResponse(status=403)

    try:
        payload = json.loads(request.body)
        bot = Bot(token=token)
        try:
            update = Update.model_validate(payload, context={"bot": bot})
            await dp.feed_update(bot, update)
        finally:
            await bot.session.close()
    except (json.JSONDecodeError, ValueError):
        logger.warning("Received an invalid Telegram update")
        return HttpResponse(status=400)
    except Exception:
        logger.exception("Failed to process Telegram webhook update")
        return HttpResponse(status=500)

    return HttpResponse(status=200)