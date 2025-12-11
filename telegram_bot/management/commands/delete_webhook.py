import requests
from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Удаление вебхука Telegram бота"

    def handle(self, *args, **options):
        bot_token = settings.TELEGRAM_BOT_TOKEN

        if not bot_token:
            self.stdout.write(
                self.style.ERROR("TELEGRAM_BOT_TOKEN не установлен в настройках")
            )
            return

        api_url = f"https://api.telegram.org/bot{bot_token}/deleteWebhook"

        try:
            self.stdout.write("Удаляю вебхук...")
            response = requests.post(api_url, timeout=10)
            response.raise_for_status()

            result = response.json()

            if result.get("ok"):
                self.stdout.write(self.style.SUCCESS("✅ Вебхук успешно удален!"))
            else:
                self.stdout.write(
                    self.style.ERROR(
                        f'❌ Ошибка при удалении вебхука: {result.get("description")}'
                    )
                )

        except requests.exceptions.RequestException as e:
            self.stdout.write(self.style.ERROR(f"❌ Ошибка соединения: {str(e)}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Неожиданная ошибка: {str(e)}"))
