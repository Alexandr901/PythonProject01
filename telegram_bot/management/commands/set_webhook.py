import requests
from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Установка вебхука для Telegram бота"

    def add_arguments(self, parser):
        parser.add_argument(
            "--url", type=str, help="URL вебхука (опционально)", default=None
        )

    def handle(self, *args, **options):
        bot_token = settings.TELEGRAM_BOT_TOKEN

        if not bot_token:
            self.stdout.write(
                self.style.ERROR("TELEGRAM_BOT_TOKEN не установлен в настройках")
            )
            return

        # Используем переданный URL или берем из настроек
        webhook_url = options["url"] or settings.TELEGRAM_WEBHOOK_URL

        if not webhook_url:
            self.stdout.write(self.style.ERROR("URL вебхука не указан"))
            return

        # Формируем URL для установки вебхука
        api_url = f"https://api.telegram.org/bot{bot_token}/setWebhook"

        # Параметры вебхука
        payload = {
            "url": webhook_url,
            "max_connections": 100,  # Максимальное количество одновременных подключений
            "allowed_updates": ["message", "callback_query"],  # Типы обновлений
        }

        try:
            self.stdout.write(f"Устанавливаю вебхук на URL: {webhook_url}")
            response = requests.post(api_url, json=payload, timeout=10)
            response.raise_for_status()

            result = response.json()

            if result.get("ok"):
                self.stdout.write(self.style.SUCCESS("✅ Вебхук успешно установлен!"))
                self.stdout.write(f"Информация о вебхуке:")
                self.stdout.write(f'  - URL: {result.get("result", {}).get("url")}')
                self.stdout.write(
                    f'  - Имеет SSL: {result.get("result", {}).get("has_custom_certificate")}'
                )
                self.stdout.write(
                    f'  - Ожидает: {result.get("result", {}).get("pending_update_count")} обновлений'
                )
            else:
                self.stdout.write(
                    self.style.ERROR(
                        f'❌ Ошибка при установке вебхука: {result.get("description")}'
                    )
                )

        except requests.exceptions.RequestException as e:
            self.stdout.write(self.style.ERROR(f"❌ Ошибка соединения: {str(e)}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Неожиданная ошибка: {str(e)}"))
