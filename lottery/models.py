from django.db import models
from django.contrib.auth.models import User

class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    numbers = models.CharField(max_length=20)
    is_auto = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '복권'
        verbose_name_plural = '복권 목록'

class RoundResult(models.Model):
    round_number = models.IntegerField()
    winning_numbers = models.CharField(max_length=20, blank=True, default='')
    first_winners = models.TextField(blank=True, default='')
    second_winners = models.TextField(blank=True, default='')
    third_winners = models.TextField(blank=True, default='')
    first_count = models.IntegerField(default=0)
    second_count = models.IntegerField(default=0)
    third_count = models.IntegerField(default=0)
    is_checked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '회차 결과'
        verbose_name_plural = '회차 결과 목록'