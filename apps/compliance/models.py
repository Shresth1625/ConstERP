from django.db import models
from apps.projects.models import Project

class ComplianceRecord(models.Model):
    TYPE_CHOICES = (
        ('GST', 'GST Filing'),
        ('INVOICE', 'Invoice Approval'),
        ('APPROVAL', 'Project Approval'),
        ('OTHER', 'Other'),
    )
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('OVERDUE', 'Overdue'),
    )

    email_subject = models.CharField(max_length=255, help_text="The original subject line of the email")
    compliance_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    
    # Optional link to a specific project if the email mentions one
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True, related_name='compliance_tasks')
    
    deadline = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    received_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_compliance_type_display()} due {self.deadline} - {self.status}"