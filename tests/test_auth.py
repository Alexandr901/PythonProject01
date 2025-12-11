import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()


@pytest.mark.django_db
class TestAuthAPI:

    def test_register_user(self, api_client):
        """Тест регистрации пользователя"""
        data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "testpass123",
            "telegram_chat_id": "123456789",
        }

        response = api_client.post("/api/auth/register/", data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["username"] == "newuser"
        assert response.data["email"] == "newuser@example.com"
        assert "password" not in response.data

    def test_login_user(self, api_client, test_user):
        """Тест авторизации пользователя"""
        data = {"username": "testuser", "password": "testpass123"}

        response = api_client.post("/api/auth/token/", data, format="json")

        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data

    def test_token_refresh(self, api_client, test_user):
        """Тест обновления токена"""
        # Сначала получаем токены
        login_data = {"username": "testuser", "password": "testpass123"}

        login_response = api_client.post("/api/auth/token/", login_data, format="json")
        refresh_token = login_response.data["refresh"]

        # Обновляем токен
        refresh_data = {"refresh": refresh_token}
        refresh_response = api_client.post(
            "/api/auth/token/refresh/", refresh_data, format="json"
        )

        assert refresh_response.status_code == status.HTTP_200_OK
        assert "access" in refresh_response.data

    def test_user_profile_authenticated(self, authenticated_api_client, test_user):
        """Тест получения профиля аутентифицированным пользователем"""
        response = authenticated_api_client.get("/api/users/me/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["username"] == test_user.username
        assert response.data["email"] == test_user.email

    def test_update_user_profile(self, authenticated_api_client, test_user):
        """Тест обновления профиля пользователя"""
        data = {"email": "updated@example.com", "telegram_chat_id": "987654321"}

        response = authenticated_api_client.patch("/api/users/me/", data, format="json")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["email"] == "updated@example.com"
        assert response.data["telegram_chat_id"] == "987654321"

    def test_user_profile_unauthenticated(self, api_client):
        """Тест, что неаутентифицированный пользователь не может получить профиль"""
        response = api_client.get("/api/users/me/")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
