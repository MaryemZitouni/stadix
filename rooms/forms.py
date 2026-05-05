from django import forms
from .models import StudyRoom, Course, Comment

class StudyRoomForm(forms.ModelForm):
    class Meta:
        model  = StudyRoom
        fields = ['name', 'subject', 'description', 'image']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ex: Maths Avancées'
            }),
            'subject': forms.Select(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Décris cette room...'
            }),
            'image': forms.FileInput(attrs={'class': 'form-input'}),
        }

class CourseUploadForm(forms.ModelForm):
    class Meta:
        model  = Course
        fields = ['title', 'pdf_file']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ex: Chapitre 1 - Les intégrales'
            }),
            'pdf_file': forms.FileInput(attrs={'class': 'form-input', 'accept': '.pdf'}),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model  = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 2,
                'placeholder': 'Ajoute un commentaire...'
            }),
        }