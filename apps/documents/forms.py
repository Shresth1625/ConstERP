from django import forms
from django.forms import inlineformset_factory
from .models import Quotation, QuotationItem, DriverAuthorization, CompanySignature, ExternalDocument

# --- QUOTATION FORMS ---

class QuotationForm(forms.ModelForm):
    class Meta:
        model = Quotation
        fields = ['client', 'project']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'project': forms.Select(attrs={'class': 'form-select'}),
        }

class QuotationItemForm(forms.ModelForm):
    class Meta:
        model = QuotationItem
        fields = ['item', 'quantity', 'rate']  # <--- Rate is included here!
        widgets = {
            'item': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'rate': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '0.01'}),
        }

QuotationItemFormSet = inlineformset_factory(
    Quotation, QuotationItem, form=QuotationItemForm,
    extra=1, 
    can_delete=True
)

# --- AUTHORIZATION & VAULT FORMS ---

class DriverAuthorizationForm(forms.ModelForm):
    class Meta:
        model = DriverAuthorization
        fields = ['driver_name', 'aadhaar_number', 'vehicle_number', 'purpose', 'project_site']
        widgets = {
            'driver_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter driver name'}),
            'aadhaar_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '12-digit Aadhaar'}),
            'vehicle_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., JH-05-AB-1234'}),
            'purpose': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Material Delivery'}),
            'project_site': forms.Select(attrs={'class': 'form-select'}),
        }

class CompanySignatureForm(forms.ModelForm):
    class Meta:
        model = CompanySignature
        fields = ['name', 'image_file', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Director Signature'}),
            'image_file': forms.FileInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class ExternalDocumentForm(forms.ModelForm):
    class Meta:
        model = ExternalDocument
        fields = ['title', 'category', 'project', 'uploaded_file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Document Title'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'project': forms.Select(attrs={'class': 'form-select'}),
            'uploaded_file': forms.FileInput(attrs={'class': 'form-control'}),
        }