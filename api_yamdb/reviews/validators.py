from django.core.exceptions import ValidationError
from django.utils import timezone


def validate_year_not_in_future(value):
    """Проверяет, что год выпуска произведения не превышает текущий."""
    current_year = timezone.now().year
    if value > current_year:
        raise ValidationError(
            f'Год выпуска {value} не может быть больше текущего '
            f'({current_year}).'
        )
