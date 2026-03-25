from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Client
from .forms import ClientForm

def client_directory(request):
    # Handle the "Add New Client" form submission
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'New Client added successfully!')
            return redirect('client_directory')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ClientForm()

    # Fetch all clients to display in the table
    clients = Client.objects.all().order_by('-id')
    
    context = {
        'clients': clients,
        'form': form,
    }
    return render(request, 'clients/directory.html', context)