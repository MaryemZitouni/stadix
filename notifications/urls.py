from django.urls import path
from . import views

urlpatterns = [
    path('',       views.notification_list,  name='notifications'),
    path('count/', views.notification_count, name='notif_count'),
    path('clear/', views.notification_clear, name='notif_clear'),
]