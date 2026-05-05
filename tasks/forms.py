from django import forms
from .models import Task, WeeklyPlan

class TaskForm(forms.ModelForm):
    class Meta:
        model  = Task
        fields = ['title', 'description', 'priority', 'status', 'due_date']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ex: Réviser le chapitre 3'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Description (optionnel)...'
            }),
            'priority': forms.Select(attrs={'class': 'form-input'}),
            'status':   forms.Select(attrs={'class': 'form-input'}),
            'due_date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date'
            }),
        }

class WeeklyPlanForm(forms.ModelForm):
    class Meta:
        model  = WeeklyPlan
        fields = ['day', 'subject', 'time', 'note']
        widgets = {
            'day': forms.Select(attrs={'class': 'form-input'}),
            'subject': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ex: Mathématiques'
            }),
            'time': forms.TimeInput(attrs={
                'class': 'form-input',
                'type': 'time'
            }),
            'note': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Note (optionnel)...'
            }),
        }