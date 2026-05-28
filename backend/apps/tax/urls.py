from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"records", views.TaxRecordViewSet, basename="tax-record")
router.register(r"gst-returns", views.GSTReturnViewSet, basename="gst-return")
router.register(r"compliance", views.ComplianceCheckViewSet, basename="compliance")

urlpatterns = router.urls
