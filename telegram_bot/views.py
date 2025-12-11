import json
import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import TelegramUser

logger = logging.getLogger(__name__)
User = get_user_model()


@csrf_exempt
@require_POST
def telegram_webhook(request):
    """Обработчик вебхука от Telegram"""
    try:
        data = json.loads(request.body)
        logger.info(f"Received Telegram webhook data: {data}")

        # Обработка сообщений
        if "message" in data:
            message = data["message"]
            chat_id = message["chat"]["id"]
            text = message.get("text", "")

            # Обработка команды /start
            if text.startswith("/start"):
                # Извлекаем токен из команды
                parts = text.split()
                if len(parts) > 1:
                    token = parts[1]
                    return handle_start_command(chat_id, message, token)

                return send_telegram_message(
                    chat_id,
                    "Пожалуйста, используйте команду /start с токеном. "
                    "Токен можно получить в настройках профиля.",
                )

            # Обработка других команд
            elif text == "/help":
                return send_telegram_message(
                    chat_id,
                    "Доступные команды:\n"
                    "/start <token> - Привязать аккаунт\n"
                    "/help - Показать справку\n"
                    "/status - Показать статус",
                )

            elif text == "/status":
                try:
                    telegram_user = TelegramUser.objects.get(chat_id=chat_id)
                    return send_telegram_message(
                        chat_id,
                        f"✅ Ваш аккаунт привязан к пользователю: {telegram_user.user.username}",
                    )
                except TelegramUser.DoesNotExist:
                    return send_telegram_message(
                        chat_id,
                        "❌ Ваш аккаунт не привязан. Используйте /start <token>",
                    )

        return JsonResponse({"status": "ok"})

    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        return JsonResponse({"error": str(e)}, status=500)


def handle_start_command(chat_id, message, token):
    """Обработка команды /start"""
    try:
        # В реальном приложении здесь должна быть логика проверки токена
        # Для примера будем искать пользователя по имени пользователя в Telegram

        username = message["chat"].get("username")
        first_name = message["chat"].get("first_name", "")
        last_name = message["chat"].get("last_name", "")

        # Создаем или обновляем пользователя
        user, created = User.objects.get_or_create(
            username=f"tg_{username}" if username else f"tg_{chat_id}",
            defaults={
                "first_name": first_name,
                "last_name": last_name,
                "password": "telegram_auth",  # В реальном приложении нужна более безопасная логика
            },
        )

        # Создаем или обновляем связь с Telegram
        telegram_user, created = TelegramUser.objects.update_or_create(
            user=user, defaults={"chat_id": chat_id, "username": username}
        )

        return send_telegram_message(
            chat_id,
            f"✅ Аккаунт успешно привязан!\n"
            f"👤 Пользователь: {user.username}\n"
            f"📅 Теперь вы будете получать уведомления о своих привычках.",
        )

    except Exception as e:
        logger.error(f"Error in start command: {str(e)}")
        return send_telegram_message(
            chat_id, "❌ Произошла ошибка при привязке аккаунта. Попробуйте позже."
        )


def send_telegram_message(chat_id, text):
    """Отправка сообщения в Telegram"""
    import requests

    bot_token = settings.TELEGRAM_BOT_TOKEN
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return JsonResponse({"status": "ok"})
    except Exception as e:
        logger.error(f"Error sending Telegram message: {str(e)}")
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def set_webhook(request):
    """Установка вебхука для Telegram бота"""
    if request.method == "POST":
        import requests

        bot_token = settings.TELEGRAM_BOT_TOKEN
        webhook_url = settings.TELEGRAM_WEBHOOK_URL

        url = f"https://api.telegram.org/bot{bot_token}/setWebhook"
        payload = {"url": webhook_url}

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return JsonResponse(response.json())
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Method not allowed"}, status=405)
