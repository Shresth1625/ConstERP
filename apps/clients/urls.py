from django.urls import path
from . import views

urlpatterns = [
    path('directory/', views.client_directory, name='client_directory'),
]