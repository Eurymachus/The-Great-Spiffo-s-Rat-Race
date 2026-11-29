"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path

from . import health
from .media import persistent_media
from .staging import robots_txt

handler400 = "config.error_views.bad_request"
handler500 = "config.error_views.server_error"
handler403 = "config.error_views.permission_denied"
handler404 = "config.error_views.page_not_found"


def admin_home(request):
    return admin.site.index(request)


def media_page(request, page_path):
    from registry.views import page_detail

    return page_detail(request, page_path=f"media/{page_path}")

urlpatterns = [
    path("robots.txt", robots_txt, name="robots-txt"),
    path("health/live/", health.liveness, name="health-live"),
    path("health/ready/", health.readiness, name="health-ready"),
    path(
        'admin/',
        admin.site.admin_view(admin_home),
        name='admin-home',
    ),
    path('admin/', admin.site.urls),
    # Managed pages use trailing slashes; stored media URLs name files directly.
    path("media/<path:page_path>/", media_page),
    path("media/<path:media_path>", persistent_media, name="persistent-media"),
    path('', include('registry.urls')),
]
