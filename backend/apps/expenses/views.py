from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from django_filters.rest_framework import DjangoFilterBackend

from .models import Expense, ExpenseCategory
from .serializers import ExpenseSerializer, ExpenseCategorySerializer


class ExpenseViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["category", "status", "expense_date"]

    def get_queryset(self):
        return Expense.objects.filter(user=self.request.user).select_related("category")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"])
    def analytics(self, request):
        user = request.user
        total = Expense.objects.filter(user=user).aggregate(total=Sum("amount"))
        category_breakdown = (
            Expense.objects.filter(user=user)
            .values("category__name")
            .annotate(total=Sum("amount"), count=Count("id"))
        )
        monthly = (
            Expense.objects.filter(user=user)
            .annotate(month=TruncMonth("expense_date"))
            .values("month")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("month")
        )
        return Response({
            "success": True,
            "data": {
                "total": total["total"] or 0,
                "category_breakdown": list(category_breakdown),
                "monthly_trend": list(monthly),
            },
        })

    @action(detail=False, methods=["get"])
    def summary(self, request):
        from django.utils import timezone
        from datetime import timedelta
        user = request.user
        now = timezone.now().date()
        month_start = now.replace(day=1)
        monthly = Expense.objects.filter(user=user, expense_date__gte=month_start)
        return Response({
            "success": True,
            "data": {
                "monthly_total": monthly.aggregate(total=Sum("amount"))["total"] or 0,
                "monthly_count": monthly.count(),
                "monthly_avg": monthly.aggregate(avg=Sum("amount") / Count("id"))["avg"] or 0,
            },
        })


class ExpenseCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseCategorySerializer
    queryset = ExpenseCategory.objects.all()
