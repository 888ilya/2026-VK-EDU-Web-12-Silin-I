from django.db import models

class QuestionManager(models.Manager):
    def get_new(self):
        return self.order_by('-created_at').select_related('author', 'author__profile').prefetch_related('tags')

    def get_hot(self):
        return self.order_by('-rating', '-created_at').select_related('author', 'author__profile').prefetch_related('tags')

    def get_by_tag(self, tag_name):
        return self.filter(tags__name=tag_name).select_related('author', 'author__profile').prefetch_related('tags')
    