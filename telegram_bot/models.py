from django.conf import settings
from django.db import models


class TelegramUser(models.Model):
    """Модель для связи пользователя с Telegram"""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="telegram_user"
    )
    chat_id = models.BigIntegerField(unique=True, verbose_name="ID чата в Telegram")
    username = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Имя пользователя в Telegram",
    )
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Telegram пользователь"
        verbose_name_plural = "Telegram пользователи"

    def __str__(self):
        return f"{self.user.username} ({self.chat_id})"
