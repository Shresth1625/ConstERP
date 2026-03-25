from django.db import models
from apps.clients.models import Client
from django.conf import settings

class Project(models.Model):
    project_name = models.CharField(max_length=255)
    location = models.TextField()
    
    # Linking the project to a specific client
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='projects')
    
    # Assigning a manager from your custom user model
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        limit_choices_to={'role': 'MANAGER'}
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.project_name

class MaterialItem(models.Model):
    CATEGORY_CHOICES = (
        ('EQUIPMENT', 'Equipment'),
        ('LABOUR', 'Labour'),
        ('MATERIALS', 'Materials'),
    )
    
    item_name = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2) # e.g., 99999999.99

    def __str__(self):
        return f"{self.item_name} ({self.get_category_display()}) - ₹{self.unit_price}"