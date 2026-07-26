from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Доступ только для администраторов (и суперпользователей)."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_admin
        )


class IsAdminOrReadOnly(permissions.BasePermission):
    """Изменять могут только администраторы, читать — все.

    Используется для категорий, жанров и произведений.
    """

    def has_permission(self, request, view):
        return (
            request.method in permissions.SAFE_METHODS
            or (
                request.user.is_authenticated
                and request.user.is_admin
            )
        )


class IsAuthorModeratorAdminOrReadOnly(permissions.BasePermission):
    """Читать могут все; изменять/удалять — автор, модератор или админ.

    Используется для отзывов и комментариев.
    """

    def has_permission(self, request, view):
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        # Дешёвые проверки — сначала; obj.author обращается к БД
        # (если объект не был получен через select_related), поэтому
        # её оставляем последней.
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_moderator
            or request.user.is_admin
            or obj.author == request.user
        )
