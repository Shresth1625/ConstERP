import os
from django.template.loader import render_to_string
from django.core.files.base import ContentFile
from weasyprint import HTML
from django.conf import settings

def generate_and_save_pdf(instance, template_name, context, filename):
    """
    A reusable engine to generate PDFs for any model (Quotations, Authorizations).
    """
    # 1. Render the HTML template with dynamic data from the database
    html_string = render_to_string(template_name, context)
    
    # 2. Convert the HTML string to a PDF using WeasyPrint
    pdf_bytes = HTML(string=html_string, base_url=settings.BASE_DIR).write_pdf()
    
    # 3. Save the generated PDF file directly into the model's database record
    instance.pdf_file.save(filename, ContentFile(pdf_bytes), save=True)
    
    return instance.pdf_file.url