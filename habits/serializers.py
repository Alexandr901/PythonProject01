from django.core.exceptions import ValidationError
from rest_framework import serializers

from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор для привычки"""

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = ("last_completed", "created_at", "updated_at")

    def validate(self, data):
        """Валидация данных привычки"""
        errors = {}

        # Исключить одновременный выбор связанной привычки и указания вознаграждения
        related_habit = data.get("related_habit")
        reward = data.get("reward")
        is_pleasant = data.get("is_pleasant", False)

        if related_habit and reward:
            raise serializers.ValidationError(
                "Нельзя одновременно указывать связанную привычку и вознаграждение."
            )

        # В связанные привычки могут попадать только привычки с признаком приятной привычки
        if related_habit and not related_habit.is_pleasant:
            raise serializers.ValidationError(
                "В связанные привычки могут попадать только приятные привычки."
            )

        # У приятной привычки не может быть вознаграждения или связанной привычки
        if is_pleasant:
            if reward:
                raise serializers.ValidationError(
                    "У приятной привычки не может быть вознаграждения."
                )
            if related_habit:
                raise serializers.ValidationError(
                    "У приятной привычки не может быть связанной привычки."
                )

        # Время выполнения должно быть не больше 120 секунд
        estimated_time = data.get("estimated_time")
        if estimated_time and estimated_time > 120:
            raise serializers.ValidationError(
                "Время выполнения не должно превышать 120 секунд."
            )

        # Нельзя выполнять привычку реже, чем 1 раз в 7 дней
        frequency = data.get("frequency", 1)
        if frequency > 7:
            raise serializers.ValidationError(
                "Нельзя выполнять привычку реже, чем 1 раз в 7 дней."
            )

        return data
