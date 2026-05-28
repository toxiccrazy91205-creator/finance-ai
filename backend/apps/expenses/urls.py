from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"expenses", views.ExpenseViewSet, basename="expense")
router.register(r"categories", views.ExpenseCategoryViewSet, basename="expense-category")

urlpatterns = router.urls
