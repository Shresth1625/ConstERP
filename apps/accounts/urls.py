from django.urls import path
from . import views

urlpatterns = [
    path('employees/', views.employee_directory, name='employee_directory'),
    path('drivers/', views.driver_directory, name='driver_directory'),
    path('command-center/', views.command_center, name='command_center'),
    path('vehicles/', views.vehicle_directory, name='vehicle_directory'),
]