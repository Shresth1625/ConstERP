from django.contrib.auth.models import AbstractUser
from django.db import models
from apps.projects.models import Project

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('staff', 'Staff'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='staff')

# --- NEW: Vehicle Master Data ---
class Vehicle(models.Model):
    EQUIPMENT_CHOICES = [
        ('MIXER', 'Transit Mixer'),
        ('LOADER', 'Wheel Loader'),
        ('BOOM', 'Boom Placer'),
        ('TRUCK', 'Transport Truck'),
        ('EXCAVATOR', 'Excavator'),
        ('OTHER', 'Other Equipment'),
    ]
    registration_number = models.CharField(max_length=50, unique=True, help_text="e.g., JH-05-AB-1234")
    equipment_type = models.CharField(max_length=20, choices=EQUIPMENT_CHOICES)
    make_and_model = models.CharField(max_length=150, help_text="e.g., Caterpillar 1.7 CUM")
    date_added = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.registration_number} - {self.get_equipment_type_display()}"

class Employee(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', 'Active & Working'),
        ('ON_LEAVE', 'Currently On Leave')
    ]
    name = models.CharField(max_length=150)
    designation = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    joined_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.name

class Driver(models.Model):
    STATUS_CHOICES = [
        ('AVAILABLE', 'At Yard / Available'),
        ('DEPLOYED', 'Deployed to Site'),
        ('ON_LEAVE', 'Currently On Leave')
    ]
    name = models.CharField(max_length=150)
    license_number = models.CharField(max_length=50, unique=True)
    phone = models.CharField(max_length=20)
    
    # --- UPGRADED: Now links directly to the Official Vehicle Database ---
    assigned_vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_drivers')
    
    current_site = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True, related_name='deployed_fleet')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')

    def __str__(self):
        return self.name

class LeaveRecord(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, null=True, blank=True, related_name='leaves')
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, null=True, blank=True, related_name='leaves')
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.CharField(max_length=255)
    is_approved = models.BooleanField(default=True)
    logged_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        person = self.employee.name if self.employee else self.driver.name
        return f"{person} Leave: {self.start_date} to {self.end_date}"