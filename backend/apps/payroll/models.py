from django.db import models
from django.conf import settings
from apps.common.models import BaseModel


class Employee(BaseModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="employee_profile")
    employee_id = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    joining_date = models.DateField()
    bank_account = models.CharField(max_length=50, blank=True)
    pan_number = models.CharField(max_length=20, blank=True)
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.employee_id} - {self.user.get_full_name()}"


class SalaryStructure(BaseModel):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="salary_structures")
    basic = models.DecimalField(max_digits=12, decimal_places=2)
    hra = models.DecimalField(max_digits=12, decimal_places=2)
    da = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    conveyance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    medical = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    special = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    bonus = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    pf_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    other_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    effective_from = models.DateField()

    def __str__(self):
        return f"Salary - {self.employee.employee_id}"


class Payroll(BaseModel):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processed", "Processed"),
        ("paid", "Paid"),
        ("cancelled", "Cancelled"),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="payrolls")
    month = models.IntegerField()
    year = models.IntegerField()
    salary_structure = models.ForeignKey(SalaryStructure, on_delete=models.SET_NULL, null=True)
    gross_pay = models.DecimalField(max_digits=12, decimal_places=2)
    total_deductions = models.DecimalField(max_digits=12, decimal_places=2)
    net_pay = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    payment_date = models.DateField(null=True, blank=True)
    payslip_file = models.FileField(upload_to="payslips/", blank=True, null=True)

    class Meta:
        ordering = ["-year", "-month"]
        unique_together = ["employee", "month", "year"]

    def __str__(self):
        return f"Payroll - {self.employee.employee_id} - {self.month}/{self.year}"
