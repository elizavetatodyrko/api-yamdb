from rest_framework import permissions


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
        return (
            request.method in permissions.SAFE_METHODS
            or obj.author == request.user
            or request.user.is_moderator
            or request.user.is_admin
        )
