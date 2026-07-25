import csv
import os

from django.core.management.base import BaseCommand
from django.conf import settings

from reviews.models import Category, Comment, Genre, GenreTitle, Review, Title
from users.models import User

DATA_DIR = os.path.join(settings.BASE_DIR, 'static', 'data')


class Command(BaseCommand):
    """Загружает содержимое csv-файлов из static/data в базу данных.

    Данные из "внешнего мира" могут быть неидеальны: пропуски,
    несуществующие внешние ключи, дубликаты. Такие строки пропускаются,
    а в конце выводится сводка по каждому файлу.

    Использование:
        python manage.py import_csv
        python manage.py import_csv --path=/other/dir
    """

    help = 'Импортирует users/category/genre/titles/genre_title/' \
           'review/comments из csv в БД.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--path', type=str, default=DATA_DIR,
            help='Директория с csv-файлами (по умолчанию static/data).'
        )

    def handle(self, *args, **options):
        path = options['path']
        self.stdout.write(f'Импортирую csv из: {path}')

        self.import_users(path)
        self.import_simple(path, 'category.csv', Category)
        self.import_simple(path, 'genre.csv', Genre)
        self.import_titles(path)
        self.import_genre_title(path)
        self.import_reviews(path)
        self.import_comments(path)

        self.stdout.write(self.style.SUCCESS('Импорт завершён.'))

    # -- helpers --------------------------------------------------------

    def _rows(self, path, filename):
        filepath = os.path.join(path, filename)
        if not os.path.exists(filepath):
            self.stdout.write(
                self.style.WARNING(f'Файл {filename} не найден, пропускаю.')
            )
            return []
        with open(filepath, newline='', encoding='utf-8') as f:
            return list(csv.DictReader(f))

    # -- importers --------------------------------------------------------

    def import_users(self, path):
        rows = self._rows(path, 'users.csv')
        created, skipped = 0, 0
        for row in rows:
            try:
                User.objects.update_or_create(
                    id=row['id'],
                    defaults={
                        'username': row['username'],
                        'email': row['email'],
                        'role': row.get('role') or User.USER,
                        'bio': row.get('bio') or '',
                        'first_name': row.get('first_name') or '',
                        'last_name': row.get('last_name') or '',
                    },
                )
                created += 1
            except Exception as e:
                skipped += 1
                self.stdout.write(self.style.WARNING(
                    f'users.csv строка {row}: пропущена ({e})'
                ))
        self.stdout.write(
            f'users.csv: {created} загружено, {skipped} пропущено')

    def import_simple(self, path, filename, model):
        rows = self._rows(path, filename)
        created, skipped = 0, 0
        for row in rows:
            try:
                model.objects.update_or_create(
                    id=row['id'],
                    defaults={'name': row['name'], 'slug': row['slug']},
                )
                created += 1
            except Exception as e:
                skipped += 1
                self.stdout.write(self.style.WARNING(
                    f'{filename} строка {row}: пропущена ({e})'
                ))
        self.stdout.write(
            f'{filename}: {created} загружено, {skipped} пропущено')

    def import_titles(self, path):
        rows = self._rows(path, 'titles.csv')
        created, skipped = 0, 0
        for row in rows:
            try:
                category = None
                if row.get('category'):
                    category = Category.objects.filter(
                        id=row['category']
                    ).first()
                Title.objects.update_or_create(
                    id=row['id'],
                    defaults={
                        'name': row['name'],
                        'year': row['year'],
                        'category': category,
                    },
                )
                created += 1
            except Exception as e:
                skipped += 1
                self.stdout.write(self.style.WARNING(
                    f'titles.csv строка {row}: пропущена ({e})'
                ))
        self.stdout.write(
            f'titles.csv: {created} загружено, {skipped} пропущено')

    def import_genre_title(self, path):
        rows = self._rows(path, 'genre_title.csv')
        created, skipped = 0, 0
        for row in rows:
            try:
                title = Title.objects.filter(id=row['title_id']).first()
                genre = Genre.objects.filter(id=row['genre_id']).first()
                if title is None or genre is None:
                    raise ValueError('title_id или genre_id не найден')
                GenreTitle.objects.update_or_create(
                    id=row['id'], defaults={'title': title, 'genre': genre}
                )
                created += 1
            except Exception as e:
                skipped += 1
                self.stdout.write(self.style.WARNING(
                    f'genre_title.csv строка {row}: пропущена ({e})'
                ))
        self.stdout.write(
            f'genre_title.csv: {created} загружено, {skipped} пропущено'
        )

    def import_reviews(self, path):
        rows = self._rows(path, 'review.csv')
        created, skipped = 0, 0
        for row in rows:
            try:
                title = Title.objects.filter(id=row['title_id']).first()
                author = User.objects.filter(id=row['author']).first()
                if title is None or author is None:
                    raise ValueError('title_id или author не найден')
                defaults = {
                    'title': title,
                    'text': row['text'],
                    'author': author,
                    'score': row['score'],
                }
                Review.objects.update_or_create(
                    id=row['id'], defaults=defaults
                )
                # auto_now_add ignores values passed to .save(), so the
                # original csv timestamp is applied via a queryset update.
                if row.get('pub_date'):
                    Review.objects.filter(id=row['id']).update(
                        pub_date=row['pub_date']
                    )
                created += 1
            except Exception as e:
                skipped += 1
                self.stdout.write(self.style.WARNING(
                    f'review.csv строка {row}: пропущена ({e})'
                ))
        self.stdout.write(
            f'review.csv: {created} загружено, {skipped} пропущено')

    def import_comments(self, path):
        rows = self._rows(path, 'comments.csv')
        created, skipped = 0, 0
        for row in rows:
            try:
                review = Review.objects.filter(id=row['review_id']).first()
                author = User.objects.filter(id=row['author']).first()
                if review is None or author is None:
                    raise ValueError('review_id или author не найден')
                defaults = {
                    'review': review,
                    'text': row['text'],
                    'author': author,
                }
                Comment.objects.update_or_create(
                    id=row['id'], defaults=defaults
                )
                if row.get('pub_date'):
                    Comment.objects.filter(id=row['id']).update(
                        pub_date=row['pub_date']
                    )
                created += 1
            except Exception as e:
                skipped += 1
                self.stdout.write(self.style.WARNING(
                    f'comments.csv строка {row}: пропущена ({e})'
                ))
        self.stdout.write(
            f'comments.csv: {created} загружено, {skipped} пропущено'
        )
