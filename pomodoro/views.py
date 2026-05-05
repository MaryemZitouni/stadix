from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json

from .models import PomodoroSession

@login_required
def pomodoro_view(request):
    # Stats du user
    sessions   = PomodoroSession.objects.filter(user=request.user, completed=True)
    total_sess = sessions.count()
    total_min  = sum(s.duration for s in sessions)
    total_hrs  = round(total_min / 60, 1)

    return render(request, 'pomodoro/pomodoro.html', {
        'total_sessions': total_sess,
        'total_hours':    total_hrs,
        'total_minutes':  total_min,
    })


@require_POST
@login_required
def save_session(request):
    """Appelé en AJAX quand une session Pomodoro est terminée"""
    try:
        data     = json.loads(request.body)
        duration = int(data.get('duration', 25))

        # Sauvegarde la session
        PomodoroSession.objects.create(
            user      = request.user,
            duration  = duration,
            completed = True,
        )

        # Ajoute du temps d'étude + points au user
        request.user.study_time += duration
        request.user.points     += 15
        request.user.save()

        return JsonResponse({
            'status':     'ok',
            'points':     request.user.points,
            'study_time': request.user.study_time,
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)