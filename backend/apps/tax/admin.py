from django.contrib import admin
from .models import TaxRecord, GSTReturn, ComplianceCheck

admin.site.register(TaxRecord)
admin.site.register(GSTReturn)
admin.site.register(ComplianceCheck)
