from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Habit(models.Model):
    """Модель привычки"""

    DAILY = 1
    WEEKLY = 7

    FREQUENCY_CHOICES = [
        (DAILY, "Ежедневно"),
        (2, "Каждые 2 дня"),
        (3, "Каждые 3 дня"),
        (4, "Каждые 4 дня"),
        (5, "Каждые 5 дней"),
        (6, "Каждые 6 дней"),
        (WEEKLY, "Еженедельно"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Пользователь",
        related_name="habits",
    )

    place = models.CharField(
        max_length=255,
        verbose_name="Место выполнения",
        help_text="Место, в котором необходимо выполнять привычку",
    )

    time = models.TimeField(
        verbose_name="Время выполнения",
        help_text="Время, когда необходимо выполнять привычку",
    )

    action = models.CharField(
        max_length=500,
        verbose_name="Действие",
        help_text="Действие, которое представляет собой привычка",
    )

    is_pleasant = models.BooleanField(
        default=False,
        verbose_name="Приятная привычка",
        help_text="Признак приятной привычки",
    )

    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Связанная привычка",
        help_text="Приятная привычка, связанная с полезной",
        related_name="related_to",
    )

    frequency = models.PositiveSmallIntegerField(
        default=DAILY,
        choices=FREQUENCY_CHOICES,
        verbose_name="Периодичность",
        help_text="Периодичность выполнения привычки (в днях)",
    )

    reward = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Вознаграждение",
        help_text="Чем пользователь должен себя вознаградить после выполнения",
    )

    estimated_time = models.PositiveSmallIntegerField(
        verbose_name="Время на выполнение (в секундах)",
        help_text="Время, которое предположительно потратит пользователь",
    )

    is_public = models.BooleanField(
        default=False,
        verbose_name="Публичная привычка",
        help_text="Привычка публична и видна другим пользователям",
    )

    last_completed = models.DateTimeField(
        null=True, blank=True, verbose_name="Последнее выполнение"
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["time"]
        constraints = [
            models.CheckConstraint(
                check=models.Q(estimated_time__lte=120),
                name="estimated_time_max_120_seconds",
            ),
            models.CheckConstraint(
                check=models.Q(frequency__gte=1) & models.Q(frequency__lte=7),
                name="frequency_between_1_and_7_days",
            ),
        ]

    def __str__(self):
        return f"Я буду {self.action} в {self.time} в {self.place}"

    def clean(self):
        """Валидация модели"""
        errors = {}

        # Время выполнения должно быть не больше 120 секунд
        if self.estimated_time and self.estimated_time > 120:
            errors["estimated_time"] = (
                "Время выполнения не должно превышать 120 секунд."
            )

        # Исключить одновременный выбор связанной привычки и указания вознаграждения
        if self.related_habit and self.reward:
            errors["related_habit"] = (
                "Нельзя одновременно указывать связанную привычку и вознаграждение."
            )
            errors["reward"] = (
                "Нельзя одновременно указывать связанную привычку и вознаграждение."
            )

        # В связанные привычки могут попадать только привычки с признаком приятной привычки
        if self.related_habit and not self.related_habit.is_pleasant:
            errors["related_habit"] = (
                "В связанные привычки могут попадать только приятные привычки."
            )

        # У приятной привычки не может быть вознаграждения или связанной привычки
        if self.is_pleasant:
            if self.reward:
                errors["reward"] = "У приятной привычки не может быть вознаграждения."
            if self.related_habit:
                errors["related_habit"] = (
                    "У приятной привычки не может быть связанной привычки."
                )

        # Нельзя выполнять привычку реже, чем 1 раз в 7 дней
        if self.frequency > 7:
            errors["frequency"] = "Нельзя выполнять привычку реже, чем 1 раз в 7 дней."

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
