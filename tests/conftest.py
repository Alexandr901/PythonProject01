import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


@pytest.fixture
def api_client():
    """Фикстура для API клиента"""
    return APIClient()


@pytest.fixture
def test_user(db):
    """Фикстура для тестового пользователя"""
    user = User.objects.create_user(
        username="testuser", email="test@example.com", password="testpass123"
    )
    return user


@pytest.fixture
def authenticated_api_client(api_client, test_user):
    """Фикстура для аутентифицированного API клиента"""
    # Создаем JWT токен вручную
    refresh = RefreshToken.for_user(test_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
    return api_client


@pytest.fixture
def another_user(db):
    """Фикстура для другого пользователя"""
    return User.objects.create_user(
        username="anotheruser", email="another@example.com", password="testpass123"
    )


@pytest.fixture
def test_habit(db, test_user):
    """Фикстура для тестовой привычки"""
    from habits.models import Habit

    return Habit.objects.create(
        user=test_user,
        place="Дом",
        time="09:00:00",
        action="Пить воду",
        estimated_time=30,
        frequency=1,
        is_public=True,
    )


@pytest.fixture
def private_habit(db, test_user):
    """Фикстура для приватной привычки"""
    from habits.models import Habit

    return Habit.objects.create(
        user=test_user,
        place="Дом",
        time="10:00:00",
        action="Приватная привычка",
        estimated_time=30,
        frequency=1,
        is_public=False,
    )


@pytest.fixture
def pleasant_habit(db, test_user):
    """Фикстура для приятной привычки"""
    from habits.models import Habit

    return Habit.objects.create(
        user=test_user,
        place="Дом",
        time="11:00:00",
        action="Читать книгу",
        estimated_time=30,
        frequency=1,
        is_pleasant=True,
    )
