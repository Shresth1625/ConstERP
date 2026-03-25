from django.urls import path
from . import views

urlpatterns = [
    path('create-quotation/', views.create_quotation, name='create_quotation'),
    path('create-authorization/', views.create_authorization, name='create_authorization'),
    path('vault/', views.document_vault, name='document_vault'),
    
    # --- NEW DIRECTORY ROUTES ---
    path('quotations/', views.quotation_directory, name='quotation_directory'),
    path('authorizations/', views.authorization_directory, name='authorization_directory'),
]