from django.urls import path
from . import views

urlpatterns = [
    path('directory/', views.project_directory, name='project_directory'),
]