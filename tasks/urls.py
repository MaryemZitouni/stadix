from django.urls import path
from . import views

urlpatterns = [
    # To-Do List
    path('',                  views.task_list,   name='task_list'),
    path('create/',           views.task_create, name='task_create'),
    path('<int:pk>/update/',  views.task_update, name='task_update'),
    path('<int:pk>/delete/',  views.task_delete, name='task_delete'),
    path('<int:pk>/toggle/',  views.task_toggle, name='task_toggle'),
    # Planning
    path('planning/',              views.planning_view, name='planning'),
    path('planning/create/',       views.plan_create,   name='plan_create'),
    path('planning/<int:pk>/delete/', views.plan_delete, name='plan_delete'),
]