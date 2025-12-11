import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from habits.models import Habit

User = get_user_model()


@pytest.mark.django_db
class TestHabitModel:

    def test_create_habit(self, test_user):
        """Тест создания привычки"""
        habit = Habit.objects.create(
            user=test_user,
            place="Дом",
            time="09:00:00",
            action="Пить воду",
            estimated_time=30,
            frequency=1,
            is_public=True,
        )

        assert habit.user == test_user
        assert habit.place == "Дом"
        assert habit.action == "Пить воду"
        assert habit.estimated_time == 30
        assert habit.frequency == 1
        assert habit.is_public == True
        assert str(habit) == "Я буду Пить воду в 09:00:00 в Дом"

    def test_habit_validation_estimated_time(self, test_user):
        """Тест валидации времени выполнения"""
        with pytest.raises(ValidationError) as exc:
            habit = Habit(
                user=test_user,
                place="Дом",
                time="09:00:00",
                action="Тест",
                estimated_time=150,  # Больше 120 секунд
                frequency=1,
            )
            habit.full_clean()

        assert "estimated_time" in str(exc.value)

    def test_pleasant_habit_constraints(self, test_user):
        """Тест ограничений для приятной привычки"""
        # Нельзя создать приятную привычку с вознаграждением
        habit = Habit(
            user=test_user,
            place="Дом",
            time="09:00:00",
            action="Приятная привычка",
            estimated_time=30,
            frequency=1,
            is_pleasant=True,
            reward="Награда",  # Не должно быть у приятной привычки
        )

        with pytest.raises(ValidationError) as exc_info:
            habit.full_clean()

        # Проверяем, что ошибка связана с вознаграждением
        assert "reward" in str(exc_info.value)

        # Нельзя создать приятную привычку со связанной привычкой
        # Сначала создаем приятную привычку для связи
        pleasant_habit = Habit.objects.create(
            user=test_user,
            place="Дом",
            time="10:00:00",
            action="Базовая приятная привычка",
            estimated_time=30,
            frequency=1,
            is_pleasant=True,
        )

        habit2 = Habit(
            user=test_user,
            place="Дом",
            time="11:00:00",
            action="Другая приятная привычка",
            estimated_time=30,
            frequency=1,
            is_pleasant=True,
            related_habit=pleasant_habit,
        )

        with pytest.raises(ValidationError) as exc_info:
            habit2.full_clean()

        # Проверяем, что ошибка связана с related_habit
        assert "related_habit" in str(exc_info.value)

    def test_habit_frequency_constraint(self, test_user):
        """Тест ограничения частоты выполнения"""
        # Частота не может быть больше 7 дней
        with pytest.raises(ValidationError):
            habit = Habit(
                user=test_user,
                place="Дом",
                time="09:00:00",
                action="Тест",
                estimated_time=30,
                frequency=8,  # Больше 7 дней
            )
            habit.full_clean()

    def test_related_habit_must_be_pleasant(self, test_user):
        """Тест, что связанная привычка должна быть приятной"""
        # Создаем неприятную (полезную) привычку
        useful_habit = Habit.objects.create(
            user=test_user,
            place="Дом",
            time="09:00:00",
            action="Полезная привычка",
            estimated_time=30,
            frequency=1,
            is_pleasant=False,
        )

        # Нельзя связать с неприятной привычкой
        with pytest.raises(ValidationError):
            habit = Habit(
                user=test_user,
                place="Дом",
                time="10:00:00",
                action="Тест",
                estimated_time=30,
                frequency=1,
                is_pleasant=False,
                related_habit=useful_habit,
            )
            habit.full_clean()
