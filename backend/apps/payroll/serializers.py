from rest_framework import serializers
from .models import Employee, SalaryStructure, Payroll
from apps.users.serializers import UserSerializer


class EmployeeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Employee
        fields = "__all__"


class SalaryStructureSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalaryStructure
        fields = "__all__"


class PayrollSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.user.get_full_name", read_only=True)
    employee_id = serializers.CharField(source="employee.employee_id", read_only=True)

    class Meta:
        model = Payroll
        fields = "__all__"


class PayrollSummarySerializer(serializers.Serializer):
    total_employees = serializers.IntegerField()
    total_payroll = serializers.DecimalField(max_digits=14, decimal_places=2)
    average_salary = serializers.DecimalField(max_digits=12, decimal_places=2)
    monthly_breakdown = serializers.ListField()
