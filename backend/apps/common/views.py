from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count, Avg, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import datetime, date, timedelta

from apps.invoices.models import Invoice
from apps.expenses.models import Expense
from apps.payroll.models import Payroll, Employee
from apps.tax.models import TaxRecord


class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        now = timezone.now()

        invoice_data = Invoice.objects.filter(user=user).aggregate(
            total=Sum("total"), count=Count("id"),
            pending=Count("id", filter=Q(status__in=["draft", "sent"])),
            overdue=Count("id", filter=Q(status="overdue")),
        )

        expense_data = Expense.objects.filter(user=user).aggregate(
            total=Sum("amount"), count=Count("id"),
        )

        monthly_revenue = (
            Invoice.objects.filter(user=user, status="paid")
            .annotate(month=TruncMonth("paid_at"))
            .values("month")
            .annotate(total=Sum("total"))
            .order_by("-month")[:6]
        )

        monthly_expenses = (
            Expense.objects.filter(user=user)
            .annotate(month=TruncMonth("expense_date"))
            .values("month")
            .annotate(total=Sum("amount"))
            .order_by("-month")[:6]
        )

        recent_invoices = Invoice.objects.filter(user=user).order_by("-created_at")[:5]
        recent_expenses = Expense.objects.filter(user=user).order_by("-created_at")[:5]

        return Response({
            "success": True,
            "data": {
                "invoices": {
                    "total": invoice_data["total"] or 0,
                    "count": invoice_data["count"] or 0,
                    "pending": invoice_data["pending"] or 0,
                    "overdue": invoice_data["overdue"] or 0,
                },
                "expenses": {
                    "total": expense_data["total"] or 0,
                    "count": expense_data["count"] or 0,
                },
                "monthly_revenue": list(monthly_revenue),
                "monthly_expenses": list(monthly_expenses),
                "recent_invoices": [
                    {
                        "id": str(i.id),
                        "number": i.invoice_number,
                        "client": i.client.name,
                        "amount": float(i.total),
                        "status": i.status,
                    }
                    for i in recent_invoices
                ],
                "recent_expenses": [
                    {
                        "id": str(e.id),
                        "title": e.title,
                        "amount": float(e.amount),
                        "category": e.category.name if e.category else "Uncategorized",
                        "date": e.expense_date.isoformat(),
                    }
                    for e in recent_expenses
                ],
            },
        })


class ReportsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        report_type = request.query_params.get("type", "financial")
        user = request.user

        if report_type == "financial":
            return self._financial_report(user)
        elif report_type == "expense":
            return self._expense_report(user)
        elif report_type == "payroll":
            return self._payroll_report(user)
        elif report_type == "tax":
            return self._tax_report(user)
        return Response({"success": False, "message": "Invalid report type"})

    def _financial_report(self, user):
        revenue = Invoice.objects.filter(user=user, status="paid").aggregate(total=Sum("total"))["total"] or 0
        expenses = Expense.objects.filter(user=user).aggregate(total=Sum("amount"))["total"] or 0
        pending = Invoice.objects.filter(user=user, status__in=["draft", "sent"]).aggregate(total=Sum("total"))["total"] or 0
        return Response({
            "success": True,
            "data": {
                "total_revenue": float(revenue),
                "total_expenses": float(expenses),
                "net_profit": float(revenue - expenses),
                "pending_invoices": float(pending),
                "profit_margin": round(((revenue - expenses) / revenue * 100) if revenue else 0, 2),
            },
        })

    def _expense_report(self, user):
        categories = (
            Expense.objects.filter(user=user)
            .values("category__name")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("-total")
        )
        monthly = (
            Expense.objects.filter(user=user)
            .annotate(month=TruncMonth("expense_date"))
            .values("month")
            .annotate(total=Sum("amount"))
            .order_by("month")
        )
        return Response({
            "success": True,
            "data": {
                "category_breakdown": list(categories),
                "monthly_trend": list(monthly),
                "total": float(Expense.objects.filter(user=user).aggregate(total=Sum("amount"))["total"] or 0),
            },
        })

    def _payroll_report(self, user):
        total_payroll = Payroll.objects.aggregate(total=Sum("net_pay"))["total"] or 0
        avg_salary = Payroll.objects.aggregate(avg=Avg("net_pay"))["avg"] or 0
        monthly = (
            Payroll.objects.values("month", "year")
            .annotate(total=Sum("net_pay"), count=Count("id"))
            .order_by("-year", "-month")[:12]
        )
        return Response({
            "success": True,
            "data": {
                "total_payroll": float(total_payroll),
                "average_salary": float(avg_salary),
                "employee_count": Employee.objects.count(),
                "monthly_breakdown": list(monthly),
            },
        })

    def _tax_report(self, user):
        by_type = (
            TaxRecord.objects.filter(user=user)
            .values("tax_type")
            .annotate(total=Sum("tax_amount"), count=Count("id"))
        )
        return Response({
            "success": True,
            "data": {
                "breakdown": list(by_type),
                "total_pending": float(
                    TaxRecord.objects.filter(user=user, status="pending")
                    .aggregate(total=Sum("tax_amount"))["total"] or 0
                ),
                "total_paid": float(
                    TaxRecord.objects.filter(user=user, status="paid")
                    .aggregate(total=Sum("tax_amount"))["total"] or 0
                ),
            },
        })
