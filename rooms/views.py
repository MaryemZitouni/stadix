from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
from django.core.exceptions import PermissionDenied
import os

from .models import StudyRoom, Course, Comment, Rating, Like
from .forms  import StudyRoomForm, CourseUploadForm, CommentForm
from notifications.utils import send_notification


# ══════════════════════════════════════════════
#  STUDY ROOMS
# ══════════════════════════════════════════════

@login_required
def room_list(request):
    query = request.GET.get('q', '')
    rooms = StudyRoom.objects.all()
    if query:
        rooms = rooms.filter(name__icontains=query) | \
                rooms.filter(subject__icontains=query)

    joined_ids = request.user.joined_rooms.values_list('id', flat=True)

    return render(request, 'rooms/room_list.html', {
        'rooms':      rooms,
        'joined_ids': joined_ids,
        'query':      query,
    })


@login_required
def room_create(request):
    if request.method == 'POST':
        form = StudyRoomForm(request.POST, request.FILES)
        if form.is_valid():
            room = form.save(commit=False)
            room.created_by = request.user
            room.save()
            room.members.add(request.user)
            request.user.points += 10
            request.user.save()
            messages.success(request, f'Room "{room.name}" créée ! 🎉')
            return redirect('room_detail', pk=room.pk)
    else:
        form = StudyRoomForm()
    return render(request, 'rooms/room_form.html', {'form': form, 'action': 'Créer'})


@login_required
def room_edit(request, pk):
    room = get_object_or_404(StudyRoom, pk=pk)

    # Seul le créateur ou un admin peut modifier
    if request.user != room.created_by and request.user.role != 'admin':
        messages.error(request, 'Permission refusée.')
        return redirect('room_detail', pk=pk)

    if request.method == 'POST':
        form = StudyRoomForm(request.POST, request.FILES, instance=room)
        if form.is_valid():
            form.save()
            messages.success(request, 'Room mise à jour ✅')
            return redirect('room_detail', pk=pk)
    else:
        form = StudyRoomForm(instance=room)
    return render(request, 'rooms/room_form.html', {'form': form, 'action': 'Modifier', 'room': room})


@login_required
def room_delete(request, pk):
    room = get_object_or_404(StudyRoom, pk=pk)

    # Seul le créateur ou un admin peut supprimer
    if request.user != room.created_by and request.user.role != 'admin':
        messages.error(request, 'Permission refusée.')
        return redirect('room_detail', pk=pk)

    room.delete()
    messages.success(request, 'Room supprimée.')
    return redirect('room_list')


@login_required
def room_detail(request, pk):
    room      = get_object_or_404(StudyRoom, pk=pk)
    is_member = request.user in room.members.all()
    is_admin  = request.user.role == 'admin'
    courses   = room.courses.all().order_by('-uploaded_at')

    upload_form  = CourseUploadForm()
    comment_form = CommentForm()

    user_ratings = {}
    user_likes   = set()

    for course in courses:
        rating = Rating.objects.filter(course=course, user=request.user).first()
        if rating:
            user_ratings[course.id] = rating.value

    user_likes = set(
        Like.objects.filter(user=request.user, course__room=room)
                    .values_list('course_id', flat=True)
    )

    return render(request, 'rooms/room_detail.html', {
        'room':          room,
        'is_member':     is_member,
        'is_admin':      is_admin,
        'courses':       courses,
        'upload_form':   upload_form,
        'comment_form':  comment_form,
        'user_ratings':  user_ratings,
        'user_likes':    user_likes,
    })


@login_required
def room_join(request, pk):
    room = get_object_or_404(StudyRoom, pk=pk)
    room.members.add(request.user)
    messages.success(request, f'Tu as rejoint "{room.name}" ! 📖')
    return redirect('room_detail', pk=pk)


@login_required
def room_leave(request, pk):
    room = get_object_or_404(StudyRoom, pk=pk)
    if request.user == room.created_by:
        messages.error(request, 'Tu es le créateur, tu ne peux pas quitter.')
        return redirect('room_detail', pk=pk)
    room.members.remove(request.user)
    messages.info(request, f'Tu as quitté "{room.name}".')
    return redirect('room_list')


# ══════════════════════════════════════════════
#  COURS / PDF
# ══════════════════════════════════════════════

@login_required
def course_upload(request, room_pk):
    room = get_object_or_404(StudyRoom, pk=room_pk)

    if request.user not in room.members.all() and request.user.role != 'admin':
        messages.error(request, 'Tu dois rejoindre la room d\'abord.')
        return redirect('room_detail', pk=room_pk)

    if request.method == 'POST':
        form = CourseUploadForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.room        = room
            course.uploaded_by = request.user
            course.save()
            request.user.points += 20
            request.user.save()
            messages.success(request, 'PDF uploadé ! +20 points 🎉')
        else:
            messages.error(request, 'Erreur : fichier invalide.')
    return redirect('room_detail', pk=room_pk)


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    room_pk = course.room.pk

    # Seul l'uploader ou un admin peut supprimer
    if request.user != course.uploaded_by and request.user.role != 'admin':
        messages.error(request, 'Permission refusée.')
        return redirect('room_detail', pk=room_pk)

    course.delete()
    messages.success(request, 'Cours supprimé.')
    return redirect('room_detail', pk=room_pk)


@login_required
def course_download(request, pk):
    course = get_object_or_404(Course, pk=pk)

    if request.user not in course.room.members.all() and request.user.role != 'admin':
        messages.error(request, 'Tu dois rejoindre la room d\'abord.')
        return redirect('room_list')

    course.download_count += 1
    course.save()

    file_path = course.pdf_file.path
    if os.path.exists(file_path):
        response = FileResponse(open(file_path, 'rb'), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{course.title}.pdf"'
        return response
    raise Http404("Fichier introuvable.")


# ══════════════════════════════════════════════
#  COMMENTAIRES
# ══════════════════════════════════════════════

@login_required
def course_comment(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment        = form.save(commit=False)
            comment.course = course
            comment.author = request.user
            comment.save()
            send_notification(
                recipient  = course.uploaded_by,
                sender     = request.user,
                notif_type = 'comment',
                message    = f'{request.user.username} a commenté ton cours "{course.title}"',
                link       = f'/rooms/{course.room.pk}/',
            )
            messages.success(request, 'Commentaire ajouté ! ✅')
    return redirect('room_detail', pk=course.room.pk)


@login_required
def comment_delete(request, pk):
    from .models import Comment
    comment = get_object_or_404(Comment, pk=pk)
    room_pk = comment.course.room.pk

    # Seul l'auteur ou un admin peut supprimer
    if request.user != comment.author and request.user.role != 'admin':
        messages.error(request, 'Permission refusée.')
        return redirect('room_detail', pk=room_pk)

    comment.delete()
    messages.success(request, 'Commentaire supprimé.')
    return redirect('room_detail', pk=room_pk)


# ══════════════════════════════════════════════
#  RATING & LIKE
# ══════════════════════════════════════════════

@login_required
def course_rate(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        value = int(request.POST.get('value', 0))
        if 1 <= value <= 5:
            Rating.objects.update_or_create(
                course=course, user=request.user,
                defaults={'value': value}
            )
            send_notification(
                recipient  = course.uploaded_by,
                sender     = request.user,
                notif_type = 'rating',
                message    = f'{request.user.username} a noté "{course.title}" : {value}⭐',
                link       = f'/rooms/{course.room.pk}/',
            )
            messages.success(request, f'Note {value}⭐ enregistrée !')
    return redirect('room_detail', pk=course.room.pk)


@login_required
def course_like(request, pk):
    course = get_object_or_404(Course, pk=pk)
    like, created = Like.objects.get_or_create(course=course, user=request.user)
    if not created:
        like.delete()
        messages.info(request, 'Like retiré.')
    else:
        course.uploaded_by.points += 5
        course.uploaded_by.save()
        send_notification(
            recipient  = course.uploaded_by,
            sender     = request.user,
            notif_type = 'like',
            message    = f'{request.user.username} a aimé ton cours "{course.title}" ❤️',
            link       = f'/rooms/{course.room.pk}/',
        )
        messages.success(request, 'Like ajouté ! ❤️')
    return redirect('room_detail', pk=course.room.pk)