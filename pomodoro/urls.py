from django.urls import path
from . import views

urlpatterns = [
    path('',             views.pomodoro_view, name='pomodoro'),
    path('save/',        views.save_session,  name='pomodoro_save'),
]