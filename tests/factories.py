import factory
from django.contrib.auth import get_user_model

from habits.models import Habit

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    """Фабрика для создания тестовых пользователей"""

    class Meta:
        model = User

    username = factory.Sequence(lambda n: f"user_{n}")
    email = factory.Sequence(lambda n: f"user_{n}@example.com")
    password = factory.PostGenerationMethodCall("set_password", "testpass123")
    telegram_chat_id = factory.Sequence(lambda n: str(1000000000 + n))


class HabitFactory(factory.django.DjangoModelFactory):
    """Фабрика для создания тестовых привычек"""

    class Meta:
        model = Habit

    user = factory.SubFactory(UserFactory)
    place = factory.Faker("word")
    time = "09:00:00"
    action = factory.Faker("sentence", nb_words=3)
    estimated_time = 60
    frequency = 1
    is_public = True
    is_pleasant = False
    reward = ""
    related_habit = None


class PleasantHabitFactory(HabitFactory):
    """Фабрика для создания приятных привычек"""

    is_pleasant = True
    estimated_time = 30
    reward = None
    related_habit = None


class UsefulHabitFactory(HabitFactory):
    """Фабрика для создания полезных привычек с вознаграждением"""

    is_pleasant = False
    estimated_time = 90
    reward = "Вознаграждение"
    related_habit = None
