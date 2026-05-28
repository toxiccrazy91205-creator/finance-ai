from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"invoices", views.InvoiceViewSet, basename="invoice")
router.register(r"clients", views.ClientViewSet, basename="client")
router.register(r"reminders", views.PaymentReminderViewSet, basename="reminder")

urlpatterns = router.urls
