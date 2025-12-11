from django.core.exceptions import ValidationError
from rest_framework import serializers


def validate_habit_time(value):
    """Валидация времени выполнения привычки"""
    if value > 120:
        raise ValidationError("Время выполнения не должно превышать 120 секунд.")


def validate_frequency(value):
    """Валидация периодичности выполнения"""
    if value > 7:
        raise ValidationError("Нельзя выполнять привычку реже, чем 1 раз в 7 дней.")


class HabitValidator:
    """Комплексный валидатор для привычек"""

    def __call__(self, data):
        related_habit = data.get("related_habit")
        reward = data.get("reward")
        is_pleasant = data.get("is_pleasant", False)

        if related_habit and reward:
            raise serializers.ValidationError(
                "Нельзя одновременно указывать связанную привычку и вознаграждение."
            )

        if related_habit and not related_habit.is_pleasant:
            raise serializers.ValidationError(
                "В связанные привычки могут попадать только приятные привычки."
            )

        if is_pleasant and (reward or related_habit):
            raise serializers.ValidationError(
                "У приятной привычки не может быть вознаграждения или связанной привычки."
            )
