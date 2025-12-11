from rest_framework import permissions


class IsOwnerOrPublicReadOnly(permissions.BasePermission):
    """
    Разрешение, позволяющее владельцу редактировать,
    а всем остальным только читать публичные привычки
    """

    def has_object_permission(self, request, view, obj):
        # Разрешаем чтение всем для публичных привычек
        if request.method in permissions.SAFE_METHODS:
            return obj.is_public or obj.user == request.user

        # Разрешаем запись только владельцу
        return obj.user == request.user
