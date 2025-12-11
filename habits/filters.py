from django_filters import rest_framework as filters

from .models import Habit


class HabitFilter(filters.FilterSet):
    """Фильтр для привычек"""

    is_pleasant = filters.BooleanFilter(field_name="is_pleasant")
    is_public = filters.BooleanFilter(field_name="is_public")
    frequency = filters.NumberFilter(field_name="frequency")
    place = filters.CharFilter(field_name="place", lookup_expr="icontains")

    class Meta:
        model = Habit
        fields = ["is_pleasant", "is_public", "frequency", "place"]
