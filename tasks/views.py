from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Task, WeeklyPlan
from .forms  import TaskForm, WeeklyPlanForm

# ── To-Do List ─────────────────────────────────────────────────────────────────
@login_required
def task_list(request):
    tasks = Task.objects.filter(user=request.user)

    # Filtres
    status   = request.GET.get('status', '')
    priority = request.GET.get('priority', '')

    if status:
        tasks = tasks.filter(status=status)
    if priority:
        tasks = tasks.filter(priority=priority)

    # Stats
    total     = tasks.count()
    done      = Task.objects.filter(user=request.user, status='done').count()
    todo      = Task.objects.filter(user=request.user, status='todo').count()
    in_prog   = Task.objects.filter(user=request.user, status='in_progress').count()

    form = TaskForm()

    context = {
        'tasks':    tasks,
        'form':     form,
        'total':    total,
        'done':     done,
        'todo':     todo,
        'in_prog':  in_prog,
        'status':   status,
        'priority': priority,
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task      = form.save(commit=False)
            task.user = request.user
            task.save()
            # Points pour création de tâche
            request.user.points += 5
            request.user.save()
            messages.success(request, 'Tâche créée ! +5 points 🎉')
        else:
            messages.error(request, 'Erreur lors de la création.')
    return redirect('task_list')


@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            old_status = task.status
            task = form.save()
            # Bonus si tâche complétée
            if task.status == 'done' and old_status != 'done':
                request.user.points += 10
                request.user.save()
                messages.success(request, 'Tâche terminée ! +10 points 🏆')
            else:
                messages.success(request, 'Tâche mise à jour ✅')
        else:
            messages.error(request, 'Erreur lors de la mise à jour.')
    return redirect('task_list')


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.delete()
    messages.info(request, 'Tâche supprimée.')
    return redirect('task_list')


@login_required
def task_toggle(request, pk):
    """Basculer rapidement entre todo et done"""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if task.status == 'done':
        task.status = 'todo'
        task.save()
        messages.info(request, 'Tâche remise à faire.')
    else:
        task.status = 'done'
        task.save()
        request.user.points += 10
        request.user.save()
        messages.success(request, 'Tâche terminée ! +10 points 🏆')
    return redirect('task_list')


# ── Weekly Planning ────────────────────────────────────────────────────────────
@login_required
def planning_view(request):
    days_order = ['monday','tuesday','wednesday','thursday','friday','saturday','sunday']
    days_fr    = {
        'monday':    'Lundi',
        'tuesday':   'Mardi',
        'wednesday': 'Mercredi',
        'thursday':  'Jeudi',
        'friday':    'Vendredi',
        'saturday':  'Samedi',
        'sunday':    'Dimanche',
    }

    plans = WeeklyPlan.objects.filter(user=request.user)

    # Organiser par jour
    planning = {}
    for day in days_order:
        planning[day] = {
            'label': days_fr[day],
            'items': plans.filter(day=day),
        }

    form = WeeklyPlanForm()

    return render(request, 'tasks/planning.html', {
        'planning': planning,
        'form':     form,
    })


@login_required
def plan_create(request):
    if request.method == 'POST':
        form = WeeklyPlanForm(request.POST)
        if form.is_valid():
            plan      = form.save(commit=False)
            plan.user = request.user
            plan.save()
            messages.success(request, 'Cours ajouté au planning ! 📅')
        else:
            messages.error(request, 'Erreur lors de l\'ajout.')
    return redirect('planning')


@login_required
def plan_delete(request, pk):
    plan = get_object_or_404(WeeklyPlan, pk=pk, user=request.user)
    plan.delete()
    messages.info(request, 'Supprimé du planning.')
    return redirect('planning')