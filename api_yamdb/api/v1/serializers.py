from django.conf import settings
from django.contrib.auth.validators import UnicodeUsernameValidator
from rest_framework import serializers

from core.constants import USERNAME_MAX_LENGTH
from reviews.models import Category, Comment, Genre, Review, Title
from users.models import User
from users.validators import validate_username_not_me


class SignUpSerializer(serializers.Serializer):
    """POST /auth/signup/ — самостоятельная регистрация."""

    username = serializers.CharField(
        max_length=USERNAME_MAX_LENGTH,
        validators=[UnicodeUsernameValidator(), validate_username_not_me],
    )
    email = serializers.EmailField(max_length=settings.EMAIL_MAX_LENGTH)

    def validate(self, data):
        username = data['username']
        email = data['email']
        user_by_username = User.objects.filter(username=username).first()
        user_by_email = User.objects.filter(email=email).first()

        # Разрешаем повторный signup для получения нового кода —
        # но только если username и email указывают на одного пользователя.
        if user_by_username == user_by_email:
            return data

        errors = {}
        if user_by_username is not None:
            errors['username'] = 'Этот username уже занят другим email.'
        if user_by_email is not None:
            errors['email'] = 'Этот email уже используется другим username.'
        raise serializers.ValidationError(errors)


class TokenObtainSerializer(serializers.Serializer):
    """POST /auth/token/ — получение JWT по username + confirmation_code."""

    username = serializers.CharField(
        max_length=USERNAME_MAX_LENGTH,
        validators=[UnicodeUsernameValidator(), validate_username_not_me],
    )
    confirmation_code = serializers.CharField()


class UserSerializer(serializers.ModelSerializer):
    """Полный сериализатор для админского CRUD над /users/.

    Как ModelSerializer, автоматически наследует все валидаторы полей
    (включая формат username и запрет на "me") прямо из модели User.
    """

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name',
            'last_name', 'bio', 'role',
        )


class UserMeSerializer(UserSerializer):
    """Тот же набор полей, но role доступна только для чтения."""

    class Meta(UserSerializer.Meta):
        read_only_fields = ('role',)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('name', 'slug')


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ('name', 'slug')


class TitleReadSerializer(serializers.ModelSerializer):
    """Используется для безопасных методов (GET) — вложенные объекты."""

    category = CategorySerializer(read_only=True)
    genre = GenreSerializer(read_only=True, many=True)
    rating = serializers.IntegerField(default=None, read_only=True)

    class Meta:
        model = Title
        fields = (
            'id', 'name', 'year', 'rating',
            'description', 'genre', 'category',
        )


class TitleWriteSerializer(serializers.ModelSerializer):
    """Используется для небезопасных методов — принимает slug'и."""

    category = serializers.SlugRelatedField(
        slug_field='slug', queryset=Category.objects.all()
    )
    genre = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Genre.objects.all(),
        many=True,
        allow_empty=False,
    )

    class Meta:
        model = Title
        fields = (
            'id', 'name', 'year', 'description', 'genre', 'category',
        )

    def to_representation(self, instance):
        return TitleReadSerializer(instance, context=self.context).data


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field='username', read_only=True
    )

    class Meta:
        model = Review
        fields = ('id', 'text', 'author', 'score', 'pub_date')

    def validate(self, data):
        request = self.context['request']
        if request.method != 'POST':
            return data
        title_id = self.context['view'].kwargs.get('title_id')
        if Review.objects.filter(
            title_id=title_id, author=request.user
        ).exists():
            raise serializers.ValidationError(
                'Вы уже оставили отзыв на это произведение.'
            )
        return data


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field='username', read_only=True
    )

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date')
