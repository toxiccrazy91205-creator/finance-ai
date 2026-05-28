from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import Invoice, Client, PaymentReminder
from .serializers import (
    InvoiceListSerializer, InvoiceDetailSerializer, InvoiceCreateSerializer,
    ClientSerializer, PaymentReminderSerializer,
)
from apps.common.exceptions import NotFoundException


class InvoiceViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["status", "client"]

    def get_serializer_class(self):
        if self.action == "list":
            return InvoiceListSerializer
        if self.action in ["create", "update", "partial_update"]:
            return InvoiceCreateSerializer
        return InvoiceDetailSerializer

    def get_queryset(self):
        return Invoice.objects.filter(user=self.request.user).select_related("client")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"])
    def mark_sent(self, request, pk=None):
        invoice = self.get_object()
        invoice.status = "sent"
        invoice.save()
        return Response({"success": True, "message": "Invoice marked as sent"})

    @action(detail=True, methods=["post"])
    def mark_paid(self, request, pk=None):
        invoice = self.get_object()
        invoice.status = "paid"
        invoice.save()
        return Response({"success": True, "message": "Invoice marked as paid"})

    @action(detail=False, methods=["get"])
    def overdue(self, request):
        from django.utils import timezone
        invoices = self.get_queryset().filter(status="sent", due_date__lt=timezone.now().date())
        serializer = InvoiceListSerializer(invoices, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=True, methods=["post"])
    def send_reminder(self, request, pk=None):
        invoice = self.get_object()
        reminder = PaymentReminder.objects.create(
            invoice=invoice,
            message=request.data.get("message", "Payment is due"),
        )
        return Response({"success": True, "data": PaymentReminderSerializer(reminder).data})


class ClientViewSet(viewsets.ModelViewSet):
    serializer_class = ClientSerializer

    def get_queryset(self):
        return Client.objects.filter(invoices__user=self.request.user).distinct()

    def perform_create(self, serializer):
        serializer.save()


class PaymentReminderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentReminderSerializer

    def get_queryset(self):
        return PaymentReminder.objects.filter(invoice__user=self.request.user)
