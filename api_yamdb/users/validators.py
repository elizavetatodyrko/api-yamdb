from django.core.exceptions import ValidationError

from core.constants import FORBIDDEN_USERNAMES


def validate_username_not_me(value):
    """Запрещает использовать зарезервированные имена в username."""
    if value.lower() in FORBIDDEN_USERNAMES:
        raise ValidationError(
            f'Использовать имя "{value}" в качестве username запрещено.'
        )
