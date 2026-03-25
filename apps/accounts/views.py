from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Prefetch

# Import our local accounts models and forms
from .models import Employee, Driver, Vehicle
from .forms import EmployeeForm, DriverForm, VehicleForm

# Import Project model for the Command Center
from apps.projects.models import Project 

def employee_directory(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Employee added successfully!')
            return redirect('employee_directory')
    else:
        form = EmployeeForm()

    context = {
        'employees': Employee.objects.all().order_by('-id'),
        'form': form,
    }
    return render(request, 'accounts/employee_directory.html', context)

def driver_directory(request):
    if request.method == 'POST':
        form = DriverForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Driver added successfully!')
            return redirect('driver_directory')
    else:
        form = DriverForm()

    context = {
        'drivers': Driver.objects.all().order_by('-id'),
        'form': form,
    }
    return render(request, 'accounts/driver_directory.html', context)

def vehicle_directory(request):
    if request.method == 'POST':
        form = VehicleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Vehicle added to Fleet successfully!')
            return redirect('vehicle_directory')
    else:
        form = VehicleForm()

    context = {
        'vehicles': Vehicle.objects.all().order_by('-id'),
        'form': form,
    }
    return render(request, 'accounts/vehicle_directory.html', context)

def command_center(request):
    # --- The Dispatch Engine ---
    if request.method == 'POST':
        action = request.POST.get('action')
        driver_id = request.POST.get('driver_id')
        
        if action == 'dispatch' and driver_id:
            project_id = request.POST.get('project_id')
            driver = Driver.objects.get(id=driver_id)
            project = Project.objects.get(id=project_id)
            
            driver.status = 'DEPLOYED'
            driver.current_site = project
            driver.save()
            messages.success(request, f"Dispatched {driver.name} to {project.project_name}!")
            
        elif action == 'return' and driver_id:
            driver = Driver.objects.get(id=driver_id)
            
            driver.status = 'AVAILABLE'
            driver.current_site = None
            driver.save()
            messages.success(request, f"Recalled {driver.name} back to the Yard.")
            
        return redirect('command_center')

    # --- Dashboard Logic ---
    active_projects = Project.objects.prefetch_related(
        Prefetch('deployed_fleet', queryset=Driver.objects.filter(status='DEPLOYED'))
    ).all()
    
    available_fleet = Driver.objects.filter(status='AVAILABLE')
    employees_on_leave = Employee.objects.filter(status='ON_LEAVE')
    drivers_on_leave = Driver.objects.filter(status='ON_LEAVE')
    
    context = {
        'active_projects': active_projects,
        'available_fleet': available_fleet,
        'employees_on_leave': employees_on_leave,
        'drivers_on_leave': drivers_on_leave,
        'total_deployed': Driver.objects.filter(status='DEPLOYED').count(),
        'total_available': available_fleet.count(),
        'all_projects': Project.objects.all(),
    }
    return render(request, 'accounts/command_center.html', context)