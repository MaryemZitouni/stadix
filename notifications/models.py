from django.db import models
from accounts.models import CustomUser

class Notification(models.Model):
    TYPE_CHOICES = [
        ('comment', '💬 Commentaire'),
        ('like',    '❤️ Like'),
        ('rating',  '⭐ Note'),
        ('system',  '🔔 Système'),
    ]

    recipient  = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notifications')
    sender     = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sent_notifications', null=True, blank=True)
    notif_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='system')
    message    = models.CharField(max_length=300)
    link       = models.CharField(max_length=200, blank=True)
    is_read    = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"→ {self.recipient.username}: {self.message}"