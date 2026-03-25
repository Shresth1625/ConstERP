import base64
import os
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import CompanySignature, ExternalDocument, Quotation, DriverAuthorization
from .forms import QuotationForm, QuotationItemFormSet, DriverAuthorizationForm, CompanySignatureForm, ExternalDocumentForm
from .utils import generate_and_save_pdf

# --- THE SILVER BULLET FIX FOR PDF IMAGES ---
def get_image_base64(image_field):
    """Converts an image file to a Base64 string so the PDF generator can't fail to load it."""
    if image_field and hasattr(image_field, 'path') and os.path.exists(image_field.path):
        try:
            with open(image_field.path, "rb") as img_file:
                encoded_string = base64.b64encode(img_file.read()).decode('utf-8')
                ext = os.path.splitext(image_field.path)[1][1:].lower()
                ext = 'jpeg' if ext == 'jpg' else ext
                return f"data:image/{ext};base64,{encoded_string}"
        except Exception as e:
            print(f"Error converting image: {e}")
            return None
    return None

def create_quotation(request):
    if request.method == 'POST':
        form = QuotationForm(request.POST)
        formset = QuotationItemFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            quotation = form.save()
            
            instances = formset.save(commit=False)
            for instance in instances:
                instance.quotation = quotation
                instance.save()
            
            quotation.refresh_from_db()
            
            active_sig = CompanySignature.objects.filter(is_active=True).first()
            
            # --- USING THE NEW BASE64 FUNCTION ---
            sig_url = get_image_base64(active_sig.image_file) if active_sig else None
            
            generate_and_save_pdf(
                instance=quotation,
                template_name='documents/quotation_template.html',
                context={'quotation': quotation, 'signature_url': sig_url},
                filename=f"Quotation_{quotation.id:04d}.pdf"
            )
            
            messages.success(request, 'Quotation created and PDF generated successfully!')
            return redirect('quotation_directory')
    else:
        form = QuotationForm()
        formset = QuotationItemFormSet()
    
    return render(request, 'documents/create_quotation.html', {'form': form, 'formset': formset})

def create_authorization(request):
    if request.method == 'POST':
        form = DriverAuthorizationForm(request.POST)
        if form.is_valid():
            auth = form.save()
            
            active_sig = CompanySignature.objects.filter(is_active=True).first()
            
            # --- USING THE NEW BASE64 FUNCTION ---
            sig_url = get_image_base64(active_sig.image_file) if active_sig else None
            
            generate_and_save_pdf(
                instance=auth,
                template_name='documents/authorization_template.html',
                context={'auth': auth, 'signature_url': sig_url},
                filename=f"Authorization_{auth.id:04d}.pdf"
            )
            
            messages.success(request, 'Driver Authorization generated successfully!')
            return redirect('authorization_directory')
    else:
        form = DriverAuthorizationForm()
    
    return render(request, 'documents/create_authorization.html', {'form': form})

def document_vault(request):
    if request.method == 'POST':
        if 'submit_signature' in request.POST:
            sig_form = CompanySignatureForm(request.POST, request.FILES)
            if sig_form.is_valid():
                if sig_form.cleaned_data.get('is_active'):
                    CompanySignature.objects.update(is_active=False)
                sig_form.save()
                messages.success(request, 'Signature uploaded successfully!')
                return redirect('document_vault')
        
        elif 'submit_document' in request.POST:
            doc_form = ExternalDocumentForm(request.POST, request.FILES)
            if doc_form.is_valid():
                doc_form.save()
                messages.success(request, 'Document uploaded successfully!')
                return redirect('document_vault')

    sig_form = CompanySignatureForm()
    doc_form = ExternalDocumentForm()
    
    context = {
        'sig_form': sig_form,
        'doc_form': doc_form,
        'active_signature': CompanySignature.objects.filter(is_active=True).first(),
        'recent_docs': ExternalDocument.objects.order_by('-uploaded_at')[:5]
    }
    return render(request, 'documents/document_vault.html', context)

def quotation_directory(request):
    quotations = Quotation.objects.all().order_by('-created_at')
    return render(request, 'documents/quotations_directory.html', {'quotations': quotations})

def authorization_directory(request):
    authorizations = DriverAuthorization.objects.all().order_by('-created_at')
    return render(request, 'documents/authorizations_directory.html', {'authorizations': authorizations})