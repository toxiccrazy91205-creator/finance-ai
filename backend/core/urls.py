from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.users.urls")),
    path("api/invoices/", include("apps.invoices.urls")),
    path("api/expenses/", include("apps.expenses.urls")),
    path("api/payroll/", include("apps.payroll.urls")),
    path("api/tax/", include("apps.tax.urls")),
    path("api/ai/", include("apps.ai_agents.urls")),
    path("api/common/", include("apps.common.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
