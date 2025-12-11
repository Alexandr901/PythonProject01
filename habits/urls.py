from django.urls import path

from .views import (CompleteHabitView, HabitCreateView, HabitDetailView,
                    HabitListView, PublicHabitListView)

urlpatterns = [
    path("habits/", HabitListView.as_view(), name="habit-list"),
    path("habits/public/", PublicHabitListView.as_view(), name="public-habit-list"),
    path("habits/create/", HabitCreateView.as_view(), name="habit-create"),
    path("habits/<int:pk>/", HabitDetailView.as_view(), name="habit-detail"),
    path(
        "habits/<int:pk>/complete/", CompleteHabitView.as_view(), name="habit-complete"
    ),
]
