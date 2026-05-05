from django.urls import path
from . import views

urlpatterns = [
    # Rooms
    path('',                           views.room_list,       name='room_list'),
    path('create/',                    views.room_create,     name='room_create'),
    path('<int:pk>/',                  views.room_detail,     name='room_detail'),
    path('<int:pk>/edit/',             views.room_edit,       name='room_edit'),
    path('<int:pk>/delete/',           views.room_delete,     name='room_delete'),
    path('<int:pk>/join/',             views.room_join,       name='room_join'),
    path('<int:pk>/leave/',            views.room_leave,      name='room_leave'),
    # Cours
    path('<int:room_pk>/upload/',      views.course_upload,   name='course_upload'),
    path('course/<int:pk>/delete/',    views.course_delete,   name='course_delete'),
    path('course/<int:pk>/download/',  views.course_download, name='course_download'),
    path('course/<int:pk>/comment/',   views.course_comment,  name='course_comment'),
    path('course/<int:pk>/rate/',      views.course_rate,     name='course_rate'),
    path('course/<int:pk>/like/',      views.course_like,     name='course_like'),
    # Commentaires
    path('comment/<int:pk>/delete/',   views.comment_delete,  name='comment_delete'),
]