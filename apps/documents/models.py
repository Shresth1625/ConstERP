from django.db import models
from apps.clients.models import Client
from apps.projects.models import Project, MaterialItem

class Quotation(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='quotations')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='quotations')
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Auto-calculated totals [cite: 291-294]
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    gst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    final_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    # Storage for the generated PDF document [cite: 83-85, 296]
    pdf_file = models.FileField(upload_to='generated_pdfs/quotations/', null=True, blank=True)

    def __str__(self):
        return f"QTN-{self.id:04d} | {self.client.company_name}"


class QuotationItem(models.Model):
    quotation = models.ForeignKey(Quotation, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(MaterialItem, on_delete=models.PROTECT) # PROTECT prevents deleting an item if it's on a quote
    quantity = models.PositiveIntegerField(default=1)
    
    # We copy the rate here to freeze the price at the time of quotation [cite: 78]
    rate = models.DecimalField(max_digits=10, decimal_places=2) 
    
    def save(self, *args, **kwargs):
        # Auto-fill the pricing from the master database if not manually overridden [cite: 71]
        if not self.rate:
            self.rate = self.item.unit_price
        super().save(*args, **kwargs)

    @property
    def total_price(self):
        return self.quantity * self.rate

    def __str__(self):
        return f"{self.quantity}x {self.item.item_name} for QTN-{self.quotation.id:04d}"

class DriverAuthorization(models.Model):
    driver_name = models.CharField(max_length=255) # [cite: 90, 304]
    aadhaar_number = models.CharField(max_length=12) # [cite: 91, 305]
    vehicle_number = models.CharField(max_length=20) # [cite: 92]
    
    # Linking to the specific project site [cite: 93, 306]
    project_site = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='authorizations')
    
    purpose = models.TextField(help_text="e.g., issuing/receiving material") # [cite: 94, 307]
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Storage for the generated authorization PDF [cite: 96, 309]
    pdf_file = models.FileField(upload_to='generated_pdfs/authorizations/', null=True, blank=True)

    def __str__(self):
        return f"AUTH-{self.id:04d} | {self.driver_name} - {self.vehicle_number}"

# ... (Keep your existing Quotation and DriverAuthorization models) ...

class ExternalDocument(models.Model):
    """
    For uploading generic PDFs like brochures, contracts, or invoices [cite: 103-108].
    """
    CATEGORY_CHOICES = (
        ('CONTRACT', 'Contract'),
        ('INVOICE', 'Invoice'),
        ('APPROVAL', 'Approval'),
        ('BROCHURE', 'Brochure'),
        ('OTHER', 'Other'),
    )
    title = models.CharField(max_length=255)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, null=True, blank=True, related_name='documents')
    uploaded_file = models.FileField(upload_to='uploaded_docs/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.get_category_display()})"


class CompanySignature(models.Model):
    """
    Stores manager signatures and company stamps to overlay onto generated PDFs [cite: 109-113].
    """
    name = models.CharField(max_length=255, help_text="e.g., 'Manager Signature' or 'Official Company Stamp'")
    image_file = models.ImageField(upload_to='signatures/')
    is_active = models.BooleanField(default=True, help_text="Set to True to use this signature on all new PDFs.")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name