import pytest
from django.core.exceptions import ValidationError

from habits.models import Habit


@pytest.mark.django_db
class TestHabitValidators:

    def test_habit_with_both_reward_and_related_habit(self, test_user):
        """Тест, что нельзя указать одновременно и вознаграждение, и связанную привычку"""
        pleasant_habit = Habit.objects.create(
            user=test_user,
            place="Дом",
            time="10:00:00",
            action="Приятная привычка",
            estimated_time=30,
            frequency=1,
            is_pleasant=True,
        )

        with pytest.raises(ValidationError) as exc:
            habit = Habit(
                user=test_user,
                place="Дом",
                time="09:00:00",
                action="Полезная привычка",
                estimated_time=60,
                frequency=1,
                is_pleasant=False,
                reward="Шоколадка",
                related_habit=pleasant_habit,
            )
            habit.full_clean()

        assert (
            "Нельзя одновременно указывать связанную привычку и вознаграждение"
            in str(exc.value)
        )

    def test_habit_time_exceeds_limit(self, test_user):
        """Тест ограничения времени выполнения"""
        with pytest.raises(ValidationError) as exc:
            habit = Habit(
                user=test_user,
                place="Дом",
                time="09:00:00",
                action="Тест",
                estimated_time=130,  # Превышает лимит 120 секунд
                frequency=1,
            )
            habit.full_clean()

        assert "Время выполнения не должно превышать 120 секунд" in str(exc.value)

    def test_related_habit_not_pleasant(self, test_user):
        """Тест, что связанная привычка должна быть приятной"""
        # Создаем полезную (неприятную) привычку
        useful_habit = Habit.objects.create(
            user=test_user,
            place="Дом",
            time="08:00:00",
            action="Полезная привычка",
            estimated_time=30,
            frequency=1,
            is_pleasant=False,
        )

        with pytest.raises(ValidationError) as exc:
            habit = Habit(
                user=test_user,
                place="Дом",
                time="09:00:00",
                action="Тест",
                estimated_time=60,
                frequency=1,
                is_pleasant=False,
                related_habit=useful_habit,
            )
            habit.full_clean()

        assert "В связанные привычки могут попадать только приятные привычки" in str(
            exc.value
        )

    def test_pleasant_habit_cannot_have_reward(self, test_user):
        """Тест, что приятная привычка не может иметь вознаграждение"""
        with pytest.raises(ValidationError) as exc:
            habit = Habit(
                user=test_user,
                place="Дом",
                time="09:00:00",
                action="Приятная привычка",
                estimated_time=30,
                frequency=1,
                is_pleasant=True,
                reward="Награда",
            )
            habit.full_clean()

        assert "У приятной привычки не может быть вознаграждения" in str(exc.value)

    def test_pleasant_habit_cannot_have_related_habit(self, test_user):
        """Тест, что приятная привычка не может иметь связанную привычку"""
        pleasant_habit = Habit.objects.create(
            user=test_user,
            place="Дом",
            time="10:00:00",
            action="Приятная привычка",
            estimated_time=30,
            frequency=1,
            is_pleasant=True,
        )

        with pytest.raises(ValidationError) as exc:
            habit = Habit(
                user=test_user,
                place="Дом",
                time="09:00:00",
                action="Другая приятная привычка",
                estimated_time=30,
                frequency=1,
                is_pleasant=True,
                related_habit=pleasant_habit,
            )
            habit.full_clean()

        assert "У приятной привычки не может быть связанной привычки" in str(exc.value)

    def test_frequency_limit(self, test_user):
        """Тест ограничения периодичности выполнения"""
        with pytest.raises(ValidationError) as exc:
            habit = Habit(
                user=test_user,
                place="Дом",
                time="09:00:00",
                action="Тест",
                estimated_time=30,
                frequency=8,  # Больше 7 дней
            )
            habit.full_clean()

        assert "Нельзя выполнять привычку реже, чем 1 раз в 7 дней" in str(exc.value)
