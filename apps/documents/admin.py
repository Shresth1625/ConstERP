from django.contrib import admin
from django.contrib import messages
from .models import Quotation, QuotationItem, DriverAuthorization, ExternalDocument, CompanySignature
from .utils import generate_and_save_pdf

# --- New Upload Models ---

@admin.register(ExternalDocument)
class ExternalDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'project', 'uploaded_at', 'uploaded_file')
    list_filter = ('category', 'project')

@admin.register(CompanySignature)
class CompanySignatureAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'uploaded_at')
    list_editable = ('is_active',)

# --- Document Generation Models ---

class QuotationItemInline(admin.TabularInline):
    model = QuotationItem
    extra = 1

@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    inlines = [QuotationItemInline]
    list_display = ('id', 'client', 'project', 'final_amount', 'created_at', 'pdf_file')
    actions = ['generate_pdf']

    @admin.action(description='Generate PDF for selected Quotations')
    def generate_pdf(self, request, queryset):
        # 1. Fetch the currently active signature from the database
        active_signature = CompanySignature.objects.filter(is_active=True).first()
        
        # 2. Format it as a local file URI for WeasyPrint
        signature_path = f"file://{active_signature.image_file.path}" if active_signature else None

        for quotation in queryset:
            context = {
                'quotation': quotation,
                'signature_url': signature_path  # 3. Inject it into the HTML template
            }
            generate_and_save_pdf(
                instance=quotation,
                template_name='documents/quotation_template.html',
                context=context,
                filename=f"Quotation_{quotation.id:04d}.pdf"
            )
        self.message_user(request, f"Successfully generated {queryset.count()} Quotation PDF(s).", messages.SUCCESS)

@admin.register(DriverAuthorization)
class DriverAuthorizationAdmin(admin.ModelAdmin):
    list_display = ('driver_name', 'vehicle_number', 'project_site', 'created_at', 'pdf_file')
    actions = ['generate_pdf']

    @admin.action(description='Generate PDF for selected Authorizations')
    def generate_pdf(self, request, queryset):
        # 1. Fetch the currently active signature from the database
        active_signature = CompanySignature.objects.filter(is_active=True).first()
        signature_path = f"file://{active_signature.image_file.path}" if active_signature else None

        for auth in queryset:
            context = {
                'auth': auth,
                'signature_url': signature_path # 2. Inject it into the HTML template
            }
            generate_and_save_pdf(
                instance=auth,
                template_name='documents/authorization_template.html',
                context=context,
                filename=f"Authorization_{auth.id:04d}.pdf"
            )
        self.message_user(request, f"Successfully generated {queryset.count()} Authorization PDF(s).", messages.SUCCESS)