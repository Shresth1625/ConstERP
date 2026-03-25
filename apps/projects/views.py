from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Project
from .forms import ProjectForm

def project_directory(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'New Project added successfully!')
            return redirect('project_directory')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProjectForm()

    projects = Project.objects.all().order_by('-id')
    
    context = {
        'projects': projects,
        'form': form,
    }
    return render(request, 'projects/directory.html', context)