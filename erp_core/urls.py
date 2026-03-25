from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from apps.documents.models import Quotation
from apps.projects.models import Project
from apps.compliance.models import ComplianceRecord

# --- Custom Dashboard View ---
def dashboard_view(request):
    context = {
        'total_quotations': Quotation.objects.count(),
        'total_projects': Project.objects.count(),
        'pending_compliance': ComplianceRecord.objects.filter(status='PENDING').count(),
        'recent_quotations': Quotation.objects.order_by('-created_at')[:5],
        'alerts': ComplianceRecord.objects.filter(status='PENDING').order_by('deadline')[:4]
    }
    return render(request, 'dashboard.html', context)

# --- Master URL Routing ---
urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('admin/', admin.site.urls),
    
    # App URLs
    path('documents/', include('apps.documents.urls')), 
    path('projects/', include('apps.projects.urls')),
    path('clients/', include('apps.clients.urls')),
    path('accounts/', include('apps.accounts.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)