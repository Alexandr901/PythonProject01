import requests
from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Получение информации о текущем вебхуке"

    def handle(self, *args, **options):
        bot_token = settings.TELEGRAM_BOT_TOKEN

        if not bot_token:
            self.stdout.write(
                self.style.ERROR("TELEGRAM_BOT_TOKEN не установлен в настройках")
            )
            return

        api_url = f"https://api.telegram.org/bot{bot_token}/getWebhookInfo"

        try:
            response = requests.get(api_url, timeout=10)
            response.raise_for_status()

            result = response.json()

            if result.get("ok"):
                info = result.get("result", {})

                self.stdout.write("📋 Информация о вебхуке:")
                self.stdout.write(f'  - URL: {info.get("url", "Не установлен")}')
                self.stdout.write(
                    f'  - Имеет SSL: {info.get("has_custom_certificate", False)}'
                )
                self.stdout.write(
                    f'  - Ожидает обновлений: {info.get("pending_update_count", 0)}'
                )
                self.stdout.write(
                    f'  - Дата последней ошибки: {info.get("last_error_date")}'
                )
                self.stdout.write(
                    f'  - Последнее сообщение об ошибке: {info.get("last_error_message")}'
                )

                if info.get("ip_address"):
                    self.stdout.write(f'  - IP адрес: {info.get("ip_address")}')

            else:
                self.stdout.write(
                    self.style.ERROR(
                        f'❌ Ошибка при получении информации: {result.get("description")}'
                    )
                )

        except requests.exceptions.RequestException as e:
            self.stdout.write(self.style.ERROR(f"❌ Ошибка соединения: {str(e)}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Неожиданная ошибка: {str(e)}"))
