from django.db import models
from accounts.models import CustomUser

class PomodoroSession(models.Model):
    user       = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='pomodoro_sessions')
    duration   = models.IntegerField(default=25)   # en minutes
    completed  = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.duration}min - {'✅' if self.completed else '⏳'}"