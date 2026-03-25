from django.contrib import admin
from .models import ComplianceRecord

@admin.register(ComplianceRecord)
class ComplianceRecordAdmin(admin.ModelAdmin):
    list_display = ('compliance_type', 'project', 'deadline', 'status', 'email_subject')
    list_filter = ('status', 'compliance_type', 'deadline')
    search_fields = ('email_subject',)
    
    # This colors the status column so overdue tasks stand out
    def get_status_color(self, obj):
        if obj.status == 'OVERDUE':
            return 'red'
        elif obj.status == 'COMPLETED':
            return 'green'
        return 'orange'