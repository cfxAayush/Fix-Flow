from django.urls import path
from .views import (
    TicketListCreateAPIView,
    TicketDetailAPIView,
    TicketAssignAPIView,
    TicketStatusAPIView,
    TicketRateAPIView,
)


urlpatterns = [
    path("", TicketListCreateAPIView.as_view(), name="api-tickets"),
    path("<int:pk>/", TicketDetailAPIView.as_view(), name="api-ticket-detail"),
    path("<int:pk>/assign/", TicketAssignAPIView.as_view(), name="api-ticket-assign"),
    path("<int:pk>/status/", TicketStatusAPIView.as_view(), name="api-ticket-status"),
    path("<int:pk>/rate/", TicketRateAPIView.as_view(), name="api-ticket-rate"),
]
