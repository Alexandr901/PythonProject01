from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, permissions, status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from .models import Habit
from .permissions import IsOwnerOrPublicReadOnly
from .serializers import HabitSerializer


class HabitListView(generics.ListAPIView):
    """Список привычек текущего пользователя"""

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)


class PublicHabitListView(generics.ListAPIView):
    """Список публичных привычек"""

    serializer_class = HabitSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Habit.objects.filter(is_public=True)


class HabitCreateView(generics.CreateAPIView):
    """Создание привычки"""

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated]


class HabitDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Детальный просмотр, обновление и удаление привычки"""

    serializer_class = HabitSerializer
    permission_classes = [permissions.AllowAny]  # Изменено с IsOwnerOrPublicReadOnly
    queryset = Habit.objects.all()

    def get_object(self):
        """Переопределяем get_object для кастомной логики доступа"""
        try:
            obj = super().get_object()
        except Habit.DoesNotExist:
            raise NotFound(detail="Привычка не найдена")

        user = self.request.user

        # Если пользователь не аутентифицирован
        if not user.is_authenticated:
            if obj.is_public:
                return obj
            else:
                raise NotFound(detail="Привычка не найдена")

        # Если пользователь аутентифицирован
        if obj.user == user or obj.is_public:
            return obj

        # Если пользователь не владелец и привычка не публичная
        raise NotFound(detail="Привычка не найдена")

    def get_permissions(self):
        """Динамическое определение прав доступа"""
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return [permissions.IsAuthenticated(), IsOwnerOrPublicReadOnly()]
        return [permissions.AllowAny()]


class CompleteHabitView(generics.GenericAPIView):
    """Отметка привычки как выполненной"""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            habit = Habit.objects.get(pk=pk, user=request.user)
            # Здесь должна быть логика отметки выполнения
            # Например: habit.last_completed = timezone.now()
            # habit.save()
            return Response(
                {"status": "Привычка отмечена как выполненная"},
                status=status.HTTP_200_OK,
            )
        except Habit.DoesNotExist:
            return Response(
                {"error": "Привычка не найдена"}, status=status.HTTP_404_NOT_FOUND
            )
