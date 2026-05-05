from django.db import models
from accounts.models import CustomUser

class StudyRoom(models.Model):
    SUBJECT_CHOICES = [
        ('math',        '📐 Mathématiques'),
        ('info',        '💻 Informatique'),
        ('physics',     '⚛️ Physique'),
        ('chemistry',   '🧪 Chimie'),
        ('biology',     '🧬 Biologie'),
        ('english',     '🇬🇧 Anglais'),
        ('french',      '🇫🇷 Français'),
        ('history',     '📜 Histoire'),
        ('geography',   '🌍 Géographie'),
        ('economics',   '💰 Économie'),
        ('other',       '📚 Autre'),
    ]

    name        = models.CharField(max_length=100)
    subject     = models.CharField(max_length=20, choices=SUBJECT_CHOICES, default='other')
    description = models.TextField(blank=True)
    image       = models.ImageField(upload_to='rooms/', null=True, blank=True)
    created_by  = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='created_rooms')
    members     = models.ManyToManyField(CustomUser, related_name='joined_rooms', blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def member_count(self):
        return self.members.count()

    def course_count(self):
        return self.courses.count()

    def get_subject_icon(self):
        icons = {
            'math': '📐', 'info': '💻', 'physics': '⚛️',
            'chemistry': '🧪', 'biology': '🧬', 'english': '🇬🇧',
            'french': '🇫🇷', 'history': '📜', 'geography': '🌍',
            'economics': '💰', 'other': '📚',
        }
        return icons.get(self.subject, '📚')


class Course(models.Model):
    room          = models.ForeignKey(StudyRoom, on_delete=models.CASCADE, related_name='courses')
    uploaded_by   = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='uploaded_courses')
    title         = models.CharField(max_length=200)
    pdf_file      = models.FileField(upload_to='pdfs/')
    download_count = models.IntegerField(default=0)
    uploaded_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def average_rating(self):
        ratings = self.ratings.all()
        if ratings.exists():
            return round(sum(r.value for r in ratings) / ratings.count(), 1)
        return 0

    def like_count(self):
        return self.likes.count()


class Comment(models.Model):
    course     = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='comments')
    author     = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content    = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author.username} → {self.course.title}"


class Rating(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='ratings')
    user   = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    value  = models.IntegerField(choices=[(i, i) for i in range(1, 6)])

    class Meta:
        unique_together = ('course', 'user')  # 1 rating par user par cours


class Like(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='likes')
    user   = models.ForeignKey(CustomUser, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('course', 'user')  # 1 like par user par cours