from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import Sum, F
from decimal import Decimal
from .models import Quotation, QuotationItem

@receiver([post_save, post_delete], sender=QuotationItem)
def update_quotation_totals(sender, instance, **kwargs):
    """
    This function runs automatically every time a QuotationItem is saved or deleted.
    It recalculates the subtotal, GST, and final amount for the parent Quotation.
    """
    quotation = instance.quotation
    
    # Calculate the subtotal by multiplying quantity * rate for all items on this quote
    total = quotation.items.aggregate(
        total_cost=Sum(F('quantity') * F('rate'))
    )['total_cost'] or Decimal('0.00')
    
    # Assuming a standard 18% GST for construction materials (you can make this dynamic later) [cite: 79, 293]
    gst_rate = Decimal('0.18')
    gst_amount = total * gst_rate
    final_amount = total + gst_amount
    
    # Use update() instead of save() to avoid triggering infinite save loops
    Quotation.objects.filter(id=quotation.id).update(
        subtotal=total,
        gst_amount=gst_amount,
        final_amount=final_amount
    )