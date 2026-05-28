from django.contrib import admin
from .models import Employee, SalaryStructure, Payroll

admin.site.register(Employee)
admin.site.register(SalaryStructure)
admin.site.register(Payroll)
