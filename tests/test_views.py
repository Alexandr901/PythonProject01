import pytest
from rest_framework import status


@pytest.mark.django_db
class TestHabitViews:

    def test_cannot_access_private_habits_anonymous(self, api_client, private_habit):
        """Тест, что анонимный пользователь не может видеть приватные привычки"""
        response = api_client.get(f"/api/habits/{private_habit.id}/")

        # Должен вернуть 404, так как привычка приватная
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_can_view_public_habit_detail_anonymous(self, api_client, test_habit):
        """Тест, что анонимный пользователь может просматривать детали публичной привычки"""
        # Убедимся, что привычка публичная
        test_habit.is_public = True
        test_habit.save()

        response = api_client.get(f"/api/habits/{test_habit.id}/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["action"] == test_habit.action
        assert response.data["is_public"] is True

    def test_can_view_public_habit_detail_authenticated(
        self, authenticated_api_client, test_habit
    ):
        """Тест, что аутентифицированный пользователь может просматривать детали публичной привычки"""
        # Убедимся, что привычка публичная
        test_habit.is_public = True
        test_habit.save()

        response = authenticated_api_client.get(f"/api/habits/{test_habit.id}/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["action"] == test_habit.action
        assert response.data["is_public"] is True

    def test_cannot_view_private_habit_of_other_user(
        self, authenticated_api_client, another_user
    ):
        """Тест, что нельзя просматривать приватную привычку другого пользователя"""
        from habits.models import Habit

        # Создаем приватную привычку от имени другого пользователя
        private_habit = Habit.objects.create(
            user=another_user,
            place="Офис",
            time="18:00:00",
            action="Чужая приватная привычка",
            estimated_time=30,
            frequency=1,
            is_public=False,
        )

        response = authenticated_api_client.get(f"/api/habits/{private_habit.id}/")

        # Должен вернуть 404, так как привычка приватная и не принадлежит пользователю
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_can_view_own_private_habit(self, authenticated_api_client, test_habit):
        """Тест, что можно просматривать свою приватную привычку"""
        # Делаем привычку приватной
        test_habit.is_public = False
        test_habit.save()

        response = authenticated_api_client.get(f"/api/habits/{test_habit.id}/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["action"] == test_habit.action
        assert response.data["is_public"] is False
