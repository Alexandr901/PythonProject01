import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from habits.models import Habit

User = get_user_model()


@pytest.mark.django_db
class TestHabitPermissions:

    def test_anonymous_can_view_public_habit(self, api_client, test_habit):
        """Анонимный пользователь может просматривать публичную привычку"""
        test_habit.is_public = True
        test_habit.save()

        response = api_client.get(f"/api/habits/{test_habit.id}/")
        assert response.status_code == status.HTTP_200_OK

    def test_anonymous_cannot_view_private_habit(self, api_client, test_habit):
        """Анонимный пользователь не может просматривать приватную привычку"""
        test_habit.is_public = False
        test_habit.save()

        response = api_client.get(f"/api/habits/{test_habit.id}/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_user_can_view_own_private_habit(
        self, authenticated_api_client, test_habit
    ):
        """Пользователь может просматривать свою приватную привычку"""
        test_habit.is_public = False
        test_habit.save()

        response = authenticated_api_client.get(f"/api/habits/{test_habit.id}/")
        assert response.status_code == status.HTTP_200_OK

    def test_user_cannot_view_others_private_habit(
        self, authenticated_api_client, another_user
    ):
        """Пользователь не может просматривать приватную привычку другого пользователя"""
        private_habit = Habit.objects.create(
            user=another_user,
            place="Офис",
            time="18:00:00",
            action="Приватная привычка другого пользователя",
            estimated_time=30,
            frequency=1,
            is_public=False,
        )

        response = authenticated_api_client.get(f"/api/habits/{private_habit.id}/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_user_can_view_others_public_habit(
        self, authenticated_api_client, another_user
    ):
        """Пользователь может просматривать публичную привычку другого пользователя"""
        public_habit = Habit.objects.create(
            user=another_user,
            place="Парк",
            time="19:00:00",
            action="Публичная привычка другого пользователя",
            estimated_time=30,
            frequency=1,
            is_public=True,
        )

        response = authenticated_api_client.get(f"/api/habits/{public_habit.id}/")
        assert response.status_code == status.HTTP_200_OK

    def test_user_can_update_own_habit(self, authenticated_api_client, test_habit):
        """Пользователь может обновлять свою привычку"""
        data = {"action": "Обновленное действие"}
        response = authenticated_api_client.patch(
            f"/api/habits/{test_habit.id}/", data, format="json"
        )
        assert response.status_code == status.HTTP_200_OK

    def test_anonymous_cannot_create_habit(self, api_client):
        """Анонимный пользователь не может создавать привычки"""
        data = {
            "place": "Дом",
            "time": "09:00:00",
            "action": "Новая привычка",
            "estimated_time": 30,
            "frequency": 1,
        }

        response = api_client.post("/api/habits/create/", data, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_anonymous_cannot_update_habit(self, api_client, test_habit):
        """Анонимный пользователь не может обновлять привычки"""
        data = {"action": "Обновленное действие"}
        response = api_client.patch(
            f"/api/habits/{test_habit.id}/", data, format="json"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_anonymous_cannot_delete_habit(self, api_client, test_habit):
        """Анонимный пользователь не может удалять привычки"""
        response = api_client.delete(f"/api/habits/{test_habit.id}/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
