from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileUpdateForm
from .models import CustomUser

from django.core.exceptions import PermissionDenied

def admin_required(view_func):
    """Décorateur : réservé aux admins"""
    from functools import wraps
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'admin':
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bienvenue {user.username} ! 🎉')
            return redirect('dashboard')
        else:
            messages.error(request, 'Erreur lors de la création du compte.')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenue {user.username} ! 👋')
            return redirect('dashboard')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'Vous êtes déconnecté. À bientôt !')
    return redirect('login')

@login_required
def dashboard_view(request):
    from tasks.models import Task
    user     = request.user
    level    = user.get_level()
    badges   = user.get_badges()
    progress = user.get_progress_to_next_level()

    # Niveau suivant
    level_names = ['Débutant', 'Apprenti', 'Étudiant', 'Expert', 'Maître']
    current_idx = level_names.index(level['name']) if level['name'] in level_names else 0
    next_level  = level_names[current_idx + 1] if current_idx < len(level_names) - 1 else 'MAX'

    # Tâches
    recent_tasks = Task.objects.filter(user=user).order_by('-created_at')[:5]
    tasks_todo   = Task.objects.filter(user=user, status='todo').count()

    # Rooms
    my_rooms = user.joined_rooms.all()[:4]

    context = {
        'user':         user,
        'level':        level,
        'badges':       badges,
        'progress':     progress,
        'next_level':   next_level,
        'study_hours':  round(user.study_time / 60, 1),
        'recent_tasks': recent_tasks,
        'tasks_todo':   tasks_todo,
        'my_rooms':     my_rooms,
    }
    return render(request, 'dashboard.html', context)

@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour avec succès ! ✅')
            return redirect('profile')
        else:
            messages.error(request, 'Erreur lors de la mise à jour.')
    else:
        form = ProfileUpdateForm(instance=user)
    
    context = {
        'form': form,
        'level': user.get_level(),
        'badges': user.get_badges(),
        'progress': user.get_progress_to_next_level(),
        'study_hours': round(user.study_time / 60, 1),
    }
    return render(request, 'accounts/profile.html', context)

@login_required
def search_view(request):
    from rooms.models import StudyRoom, Course
    query   = request.GET.get('q', '').strip()
    rooms   = []
    courses = []

    if query:
        rooms = StudyRoom.objects.filter(
            name__icontains=query
        ) | StudyRoom.objects.filter(
            subject__icontains=query
        ) | StudyRoom.objects.filter(
            description__icontains=query
        )
        courses = Course.objects.filter(
            title__icontains=query
        )

    return render(request, 'search.html', {
        'query':   query,
        'rooms':   rooms,
        'courses': courses,
        'total':   len(list(rooms)) + len(list(courses)),
    })