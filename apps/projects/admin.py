from django.contrib import admin
from .models import Project, MaterialItem

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('project_name', 'client', 'manager', 'created_at')

@admin.register(MaterialItem)
class MaterialItemAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'category', 'unit_price')
    list_filter = ('category',)