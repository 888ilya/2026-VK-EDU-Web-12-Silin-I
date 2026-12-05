from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVector
from .managers import QuestionManager

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='Название')

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'

    def __str__(self):
        return self.name


class Question(models.Model):

    title = models.CharField(max_length=255, verbose_name='Заголовок')
    text = models.TextField(max_length=4095, verbose_name='Текст вопроса')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='questions', verbose_name='Автор')
    tags = models.ManyToManyField(Tag, related_name='questions', verbose_name='Теги')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    rating = models.IntegerField(default=0, verbose_name='Рейтинг')

    objects = QuestionManager()

    class Meta:
        verbose_name = 'Вопрос'
        verbose_name_plural = 'Вопросы'
        indexes = [
            GinIndex(
                SearchVector('title', 'text', config='russian'),
                name='question_search_gin_idx',
            ),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('question', kwargs={'question_id': self.pk})


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers', verbose_name='Вопрос')
    text = models.TextField(max_length=4095, verbose_name='Текст ответа')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='answers', verbose_name='Автор')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    is_correct = models.BooleanField(default=False, verbose_name='Правильный ответ')
    rating = models.IntegerField(default=0, verbose_name='Рейтинг')

    class Meta:
        verbose_name = 'Ответ'
        verbose_name_plural = 'Ответы'

    def __str__(self):
        return f'Ответ от {self.author} на {self.question.title}'

class LikeValue(models.IntegerChoices):
    DISLIKE = -1, 'Дизлайк'
    NONE = 0, 'Нет оценки'
    LIKE = 1, 'Лайк'

class QuestionLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name='Вопрос')
    value = models.SmallIntegerField(choices=LikeValue.choices, default=LikeValue.NONE, verbose_name='Оценка')

    class Meta:
        unique_together = ('user', 'question')
        verbose_name = 'Оценка вопроса'
        verbose_name_plural = 'Оценки вопросов'


class AnswerLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    answer = models.ForeignKey(Answer, on_delete=models.CASCADE, verbose_name='Ответ')
    value = models.SmallIntegerField(choices=LikeValue.choices, default=LikeValue.NONE, verbose_name='Оценка')

    class Meta:
        unique_together = ('user', 'answer')
        verbose_name = 'Оценка ответа'
        verbose_name_plural = 'Оценки ответов'