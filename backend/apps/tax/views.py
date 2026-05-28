from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum, Count
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend

from .models import TaxRecord, GSTReturn, ComplianceCheck
from .serializers import TaxRecordSerializer, GSTReturnSerializer, ComplianceCheckSerializer


class TaxRecordViewSet(viewsets.ModelViewSet):
    serializer_class = TaxRecordSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["tax_type", "status", "due_date"]

    def get_queryset(self):
        return TaxRecord.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        user = request.user
        total_pending = TaxRecord.objects.filter(user=user, status="pending").aggregate(total=Sum("tax_amount"))
        total_paid = TaxRecord.objects.filter(user=user, status="paid").aggregate(total=Sum("tax_amount"))
        overdue = TaxRecord.objects.filter(user=user, due_date__lt=timezone.now().date(), status="pending").count()
        return Response({
            "success": True,
            "data": {
                "total_pending": total_pending["total"] or 0,
                "total_paid": total_paid["total"] or 0,
                "overdue_count": overdue,
                "total_records": TaxRecord.objects.filter(user=user).count(),
            },
        })


class GSTReturnViewSet(viewsets.ModelViewSet):
    serializer_class = GSTReturnSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["return_type", "status", "period"]

    def get_queryset(self):
        return GSTReturn.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ComplianceCheckViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ComplianceCheckSerializer

    def get_queryset(self):
        return ComplianceCheck.objects.filter(user=self.request.user)

    @action(detail=False, methods=["get"])
    def status(self, request):
        checks = self.get_queryset().last()
        return Response({
            "success": True,
            "data": {"overall_status": "healthy" if checks and checks.status == "pass" else "review_needed"},
        })
