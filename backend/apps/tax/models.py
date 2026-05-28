from django.db import models
from django.conf import settings
from apps.common.models import BaseModel


class TaxRecord(BaseModel):
    TAX_TYPE_CHOICES = [
        ("gst", "GST"),
        ("income_tax", "Income Tax"),
        ("tds", "TDS"),
        ("custom", "Custom"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tax_records")
    tax_type = models.CharField(max_length=20, choices=TAX_TYPE_CHOICES)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    taxable_amount = models.DecimalField(max_digits=14, decimal_places=2)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2)
    filing_date = models.DateField(null=True, blank=True)
    due_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=[("pending", "Pending"), ("filed", "Filed"), ("overdue", "Overdue"), ("paid", "Paid")],
        default="pending",
    )
    transaction_id = models.CharField(max_length=100, blank=True)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["-due_date"]

    def __str__(self):
        return f"{self.get_tax_type_display()} - {self.title}"


class GSTReturn(BaseModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="gst_returns")
    return_type = models.CharField(max_length=20, choices=[("GSTR1", "GSTR-1"), ("GSTR3B", "GSTR-3B")])
    period = models.CharField(max_length=7, help_text="MM-YYYY format")
    filing_date = models.DateField(null=True, blank=True)
    due_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=[("pending", "Pending"), ("filed", "Filed"), ("overdue", "Overdue")],
        default="pending",
    )
    outward_supplies = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    inward_supplies = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    tax_payable = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    remarks = models.TextField(blank=True)

    def __str__(self):
        return f"{self.return_type} - {self.period}"


class ComplianceCheck(BaseModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="compliance_checks")
    check_type = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=[("pass", "Pass"), ("fail", "Fail"), ("warning", "Warning")])
    description = models.TextField()
    checked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.check_type} - {self.status}"
