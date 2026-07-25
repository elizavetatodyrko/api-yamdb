from django.contrib.auth.validators import UnicodeUsernameValidator
from rest_framework import serializers

from .models import User
from .validators import validate_username_not_me


class SignUpSerializer(serializers.Serializer):
    """POST /auth/signup/ — самостоятельная регистрация."""

    username = serializers.CharField(
        max_length=150,
        validators=[UnicodeUsernameValidator(), validate_username_not_me],
    )
    email = serializers.EmailField(max_length=254)

    def validate(self, data):
        username = data['username']
        email = data['email']
        user_by_username = User.objects.filter(username=username).first()
        user_by_email = User.objects.filter(email=email).first()

        # Разрешаем повторный signup для получения нового кода —
        # но только если username и email указывают на одного пользователя.
        if user_by_username != user_by_email:
            if user_by_username is not None:
                raise serializers.ValidationError(
                    {'username': 'Этот username уже занят другим email.'}
                )
            if user_by_email is not None:
                raise serializers.ValidationError(
                    {'email': 'Этот email уже используется другим username.'}
                )
        return data


class TokenObtainSerializer(serializers.Serializer):
    """POST /auth/token/ — получение JWT по username + confirmation_code."""

    username = serializers.CharField(max_length=150)
    confirmation_code = serializers.CharField()


class UserSerializer(serializers.ModelSerializer):
    """Полный сериализатор для админского CRUD над /users/."""

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name',
            'last_name', 'bio', 'role',
        )

    def validate_username(self, value):
        validate_username_not_me(value)
        return value


class UserMeSerializer(UserSerializer):
    """Тот же набор полей, но role доступна только для чтения."""

    class Meta(UserSerializer.Meta):
        read_only_fields = ('role',)
