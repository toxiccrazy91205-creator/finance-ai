from rest_framework import serializers
from .models import Invoice, InvoiceItem, Client, PaymentReminder


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = "__all__"


class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = "__all__"


class InvoiceListSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="client.name", read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id", "invoice_number", "client_name", "issue_date",
            "due_date", "status", "total", "created_at",
        ]


class InvoiceDetailSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True, read_only=True)
    client = ClientSerializer(read_only=True)

    class Meta:
        model = Invoice
        fields = "__all__"


class InvoiceCreateSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True, required=False)

    class Meta:
        model = Invoice
        exclude = ["user", "pdf_file", "sent_at", "paid_at"]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        user = self.context["request"].user
        invoice = Invoice.objects.create(user=user, **validated_data)
        for item_data in items_data:
            InvoiceItem.objects.create(invoice=invoice, **item_data)
        self._calculate_totals(invoice)
        return invoice

    def _calculate_totals(self, invoice):
        items = invoice.items.all()
        subtotal = sum(item.amount for item in items)
        tax_amount = subtotal * (invoice.tax_percentage / 100)
        total = subtotal + tax_amount - invoice.discount
        invoice.subtotal = subtotal
        invoice.tax_amount = tax_amount
        invoice.total = total
        invoice.save()


class PaymentReminderSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentReminder
        fields = "__all__"
