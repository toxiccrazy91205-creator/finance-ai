from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum, Count, Avg
from django_filters.rest_framework import DjangoFilterBackend

from .models import Employee, SalaryStructure, Payroll
from .serializers import EmployeeSerializer, SalaryStructureSerializer, PayrollSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["department", "designation"]

    def get_queryset(self):
        return Employee.objects.select_related("user")

    @action(detail=False, methods=["get"])
    def summary(self, request):
        total = Employee.objects.count()
        departments = Employee.objects.values("department").annotate(count=Count("id"))
        return Response({
            "success": True,
            "data": {"total": total, "departments": list(departments)},
        })


class PayrollViewSet(viewsets.ModelViewSet):
    serializer_class = PayrollSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["employee", "status", "month", "year"]

    def get_queryset(self):
        return Payroll.objects.select_related("employee__user")

    @action(detail=False, methods=["get"])
    def summary(self, request):
        year = request.query_params.get("year")
        month = request.query_params.get("month")
        qs = Payroll.objects.all()
        if year:
            qs = qs.filter(year=year)
        if month:
            qs = qs.filter(month=month)

        total_payroll = qs.aggregate(total=Sum("net_pay"))["total"] or 0
        avg_salary = qs.aggregate(avg=Avg("net_pay"))["avg"] or 0
        monthly = (
            Payroll.objects.values("month", "year")
            .annotate(total=Sum("net_pay"), count=Count("id"))
            .order_by("-year", "-month")[:12]
        )
        return Response({
            "success": True,
            "data": {
                "total_payroll": total_payroll,
                "average_salary": avg_salary,
                "total_employees": Employee.objects.count(),
                "monthly_breakdown": list(monthly),
            },
        })

    @action(detail=True, methods=["post"])
    def process(self, request, pk=None):
        payroll = self.get_object()
        payroll.status = "processed"
        payroll.save()
        return Response({"success": True, "message": "Payroll processed"})
