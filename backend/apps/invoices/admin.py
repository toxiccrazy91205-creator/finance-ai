from django.contrib import admin
from .models import Invoice, InvoiceItem, Client, PaymentReminder

admin.site.register(Invoice)
admin.site.register(InvoiceItem)
admin.site.register(Client)
admin.site.register(PaymentReminder)
