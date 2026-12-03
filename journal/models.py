from django.contrib.auth import get_user_model
from django.db import models
from django.urls import reverse


class Entry(models.Model):
    owner = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE,
        related_name='journal_entries',
    )
    title = models.CharField(max_length=120)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('journal:entry_detail', kwargs={'pk': self.pk})
