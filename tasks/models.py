from django.db import models
from accounts.models import CustomUser

class Task(models.Model):
    PRIORITY_CHOICES = [
        ('low',    '🟢 Faible'),
        ('medium', '🟡 Moyenne'),
        ('high',   '🔴 Haute'),
    ]

    STATUS_CHOICES = [
        ('todo',        '📋 À faire'),
        ('in_progress', '⏳ En cours'),
        ('done',        '✅ Terminé'),
    ]

    user        = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='tasks')
    title       = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    priority    = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status      = models.CharField(max_length=15, choices=STATUS_CHOICES,   default='todo')
    due_date    = models.DateField(null=True, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def is_done(self):
        return self.status == 'done'


class WeeklyPlan(models.Model):
    DAY_CHOICES = [
        ('monday',    'Lundi'),
        ('tuesday',   'Mardi'),
        ('wednesday', 'Mercredi'),
        ('thursday',  'Jeudi'),
        ('friday',    'Vendredi'),
        ('saturday',  'Samedi'),
        ('sunday',    'Dimanche'),
    ]

    user    = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='weekly_plans')
    day     = models.CharField(max_length=10, choices=DAY_CHOICES)
    subject = models.CharField(max_length=100)
    time    = models.TimeField(null=True, blank=True)
    note    = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['day', 'time']

    def __str__(self):
        return f"{self.user.username} - {self.day} - {self.subject}"