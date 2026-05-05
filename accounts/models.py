from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('admin', 'Admin'),
    )
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True, null=True)
    points = models.IntegerField(default=0)
    study_time = models.IntegerField(default=0)  # en minutes
    
    def __str__(self):
        return f"{self.username} ({self.role})"
    
    def is_student(self):
        return self.role == 'student'
    
    def is_admin_user(self):
        return self.role == 'admin'
    
    def get_level(self):
        """Calcule le niveau selon les points"""
        if self.points < 100:
            return {'name': 'Débutant', 'icon': '🌱', 'color': '#95a5a6'}
        elif self.points < 300:
            return {'name': 'Apprenti', 'icon': '📚', 'color': '#3498db'}
        elif self.points < 600:
            return {'name': 'Étudiant', 'icon': '🎓', 'color': '#9b59b6'}
        elif self.points < 1000:
            return {'name': 'Expert', 'icon': '⭐', 'color': '#f39c12'}
        else:
            return {'name': 'Maître', 'icon': '🏆', 'color': '#e74c3c'}
    
    def get_badges(self):
        """Retourne les badges obtenus"""
        badges = []
        if self.points >= 100:
            badges.append({'name': 'Premier Pas', 'icon': '🌱'})
        if self.study_time >= 60:
            badges.append({'name': '1h de Focus', 'icon': '⏱️'})
        if self.study_time >= 300:
            badges.append({'name': 'Marathonien', 'icon': '🏃'})
        if self.points >= 500:
            badges.append({'name': 'Studieux', 'icon': '📖'})
        if self.points >= 1000:
            badges.append({'name': 'Élite', 'icon': '🏆'})
        return badges
    
    def get_progress_to_next_level(self):
        """Pourcentage de progression vers le niveau suivant"""
        levels = [0, 100, 300, 600, 1000]
        for i, threshold in enumerate(levels):
            if self.points < threshold:
                prev = levels[i-1] if i > 0 else 0
                progress = ((self.points - prev) / (threshold - prev)) * 100
                return round(progress)
        return 100
    
    def get_avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return None