from datetime import timedelta
from celery import shared_task
from django.core.cache import cache
from django.contrib.auth.models import User
from django.db.models import Count, Sum, Q, Value, F
from django.db.models.functions import Coalesce
from django.utils import timezone
from .models import Tag
import requests

POPULAR_TAGS_CACHE_KEY = 'sidebar:popular_tags'
BEST_MEMBERS_CACHE_KEY = 'sidebar:best_members'
CACHE_TTL = 60 * 15  # 15 минут


@shared_task
def update_popular_tags():
    """10 тегов с наибольшим количеством вопросов за последние 3 месяца."""
    three_months_ago = timezone.now() - timedelta(days=90)
    tags = list(
        Tag.objects.annotate(
            recent_questions=Count(
                'questions',
                filter=Q(questions__created_at__gte=three_months_ago),
            )
        )
        .filter(recent_questions__gt=0)
        .order_by('-recent_questions')[:10]
        .values('name', 'recent_questions')
    )
    cache.set(POPULAR_TAGS_CACHE_KEY, tags, timeout=CACHE_TTL)
    return tags


@shared_task
def update_best_members():
    """10 пользователей с самыми популярными вопросами/ответами за последнюю неделю."""
    week_ago = timezone.now() - timedelta(days=7)
    users = list(
        User.objects.annotate(
            q_score=Coalesce(
                Sum('questions__rating', filter=Q(questions__created_at__gte=week_ago)),
                Value(0),
            ),
            a_score=Coalesce(
                Sum('answers__rating', filter=Q(answers__created_at__gte=week_ago)),
                Value(0),
            ),
        )
        .annotate(total_score=F('q_score') + F('a_score'))
        .order_by('-total_score')[:10]
        .values('id', 'username', 'first_name')
    )
    cache.set(BEST_MEMBERS_CACHE_KEY, users, timeout=CACHE_TTL)
    return users

from django.conf import settings
from django.core.mail import send_mail
from .models import Tag, Answer


@shared_task
def send_new_answer_email(answer_id):
    """Отправляет email-уведомление автору вопроса о новом ответе."""
    answer = (
        Answer.objects.select_related('question', 'question__author', 'author')
        .filter(pk=answer_id)
        .first()
    )
    if not answer:
        return

    question = answer.question
    if answer.author_id == question.author_id:
        return
    recipient_email = question.author.email
    

    subject = f'Новый ответ на ваш вопрос: {question.title}'
    message = (
        f'Здравствуйте, {question.author.first_name or question.author.username}!\n\n'
        f'Пользователь {answer.author.username} оставил ответ на ваш вопрос «{question.title}»:\n\n'
        f'{answer.text}\n\n'
        f'Перейти к вопросу: http://127.0.0.1:8000{question.get_absolute_url()}#answer-{answer.id}'
    )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient_email],
        fail_silently=False,
    )

@shared_task
def publish_new_answer(answer_id):
    """Публикует новый ответ в канал вопроса в Centrifugo."""
    answer = (
        Answer.objects.select_related('question', 'author', 'author__profile')
        .filter(pk=answer_id)
        .first()
    )
    if not answer:
        return

    avatar_url = (
        answer.author.profile.avatar.url
        if hasattr(answer.author, 'profile') and answer.author.profile.avatar
        else '/static/img/avatar.png'
    )

    payload = {
        'channel': f'questions:{answer.question_id}',
        'data': {
            'id': answer.id,
            'text': answer.text,
            'author': answer.author.first_name or answer.author.username,
            'avatar_url': avatar_url,
            'rating': answer.rating,
            'is_correct': answer.is_correct,
            'created_at': answer.created_at.strftime('%d.%m.%Y %H:%M'),
        },
    }

    requests.post(
        settings.CENTRIFUGO_API_URL,
        json=payload,
        headers={
            'Content-Type': 'application/json',
            'X-API-Key': settings.CENTRIFUGO_API_KEY,
        },
        timeout=5,
    )