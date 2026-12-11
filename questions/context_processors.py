from django.core.cache import cache
from .tasks import (
    POPULAR_TAGS_CACHE_KEY,
    BEST_MEMBERS_CACHE_KEY,
    update_popular_tags,
    update_best_members,
)


def sidebar_data(request):
    popular_tags = cache.get(POPULAR_TAGS_CACHE_KEY)
    if popular_tags is None:
        popular_tags = update_popular_tags()

    best_members = cache.get(BEST_MEMBERS_CACHE_KEY)
    if best_members is None:
        best_members = update_best_members()

    return {
        'popular_tags': popular_tags,
        'best_members': best_members,
    }