from django.contrib import admin

from .models import Habit


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = (
        "action",
        "user",
        "time",
        "place",
        "is_pleasant",
        "is_public",
        "frequency",
    )
    list_filter = ("is_pleasant", "is_public", "frequency", "user")
    search_fields = ("action", "place", "user__username")
    readonly_fields = ("created_at", "updated_at", "last_completed")
    fieldsets = (
        ("Основная информация", {"fields": ("user", "action", "place", "time")}),
        (
            "Настройки привычки",
            {"fields": ("is_pleasant", "related_habit", "frequency", "estimated_time")},
        ),
        (
            "Вознаграждение",
            {
                "fields": ("reward",),
                "description": "Укажите вознаграждение ИЛИ связанную привычку, но не оба варианта",
            },
        ),
        ("Видимость", {"fields": ("is_public",)}),
        (
            "Даты",
            {
                "fields": ("last_completed", "created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )
