import pytest
from django.core.exceptions import ValidationError

from habits.validators import validate_frequency, validate_habit_time


class TestCustomValidators:

    def test_validate_habit_time_valid(self):
        """Тест валидации времени выполнения (валидное значение)"""
        # Не должно вызывать исключения
        validate_habit_time(90)

    def test_validate_habit_time_invalid(self):
        """Тест валидации времени выполнения (невалидное значение)"""
        with pytest.raises(ValidationError) as exc:
            validate_habit_time(150)

        assert "Время выполнения не должно превышать 120 секунд" in str(exc.value)

    def test_validate_frequency_valid(self):
        """Тест валидации периодичности (валидное значение)"""
        validate_frequency(5)

    def test_validate_frequency_invalid_high(self):
        """Тест валидации периодичности (слишком большое значение)"""
        with pytest.raises(ValidationError) as exc:
            validate_frequency(10)

        assert "Нельзя выполнять привычку реже, чем 1 раз в 7 дней" in str(exc.value)
