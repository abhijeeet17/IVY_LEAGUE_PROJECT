"""
Root URL Configuration for Ivy League Opportunity Intelligence System.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Home redirect
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),

    # App routes
    path('dashboard/', include('ivy_intelligence.apps.opportunities.urls_dashboard')),
    path('opportunities/', include('ivy_intelligence.apps.opportunities.urls')),
    path('students/', include('ivy_intelligence.apps.students.urls')),
    path('community/', include('ivy_intelligence.apps.community.urls')),
    path('incoscore/', include('ivy_intelligence.apps.incoscore.urls')),

    # REST API
    path('api/opportunities/', include('ivy_intelligence.apps.opportunities.api_urls')),
    path('api/students/', include('ivy_intelligence.apps.students.api_urls')),
    path('api/community/', include('ivy_intelligence.apps.community.api_urls')),
    path('api/incoscore/', include('ivy_intelligence.apps.incoscore.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
