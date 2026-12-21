"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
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
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from accounts.views import home, login_page, dashboard_page, register_page, help_page

from tickets.views import (
    my_tickets_page,
    raise_ticket_page,
    staff_queue_page,
    staff_ticket_detail_page,
    resident_ticket_detail_page,
    notices_page,
    AnnouncementListCreateAPIView,
)
from reports.views import report_page

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('login/', login_page, name='login-page'),
    path('dashboard/', dashboard_page, name='dashboard-page'),

    path('api/auth/', include('accounts.urls')),
    path('api/tickets/', include('tickets.urls')),
    path(
        'api/announcements/',
        AnnouncementListCreateAPIView.as_view(),
        name='api-announcements',
    ),
    path('my-tickets/', my_tickets_page, name='my-tickets'),
    path('raise-ticket/', raise_ticket_page, name='raise-ticket'),
    path('staff/queue/', staff_queue_page, name='staff-queue'),
    path('staff/ticket/<int:pk>/', staff_ticket_detail_page, name='staff-ticket-detail'),
    path('my-tickets/<int:pk>/', resident_ticket_detail_page, name='resident-ticket-detail'),
    path('notices/', notices_page, name='notices-page'),
    path('api/reports/', include('reports.urls')),
    path("reports/", report_page, name="reports-page"),
    path("register/", register_page, name="register-page"),
    path("help/", help_page, name="help-page"),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

