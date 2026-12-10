from django.db.models import Q
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated

from .models import Ticket , Category
from .serializers import TicketSerializer

from django.contrib.auth.decorators import login_required
from django.shortcuts import render


def visible_tickets_for(user):
    """Role ke hisaab se user ko kaunse tickets dikhen."""
    qs = Ticket.objects.select_related("category", "created_by", "assigned_to")

    if user.role == "resident":
        return qs.filter(created_by=user)
    if user.role == "staff":
        return qs.filter(Q(status=Ticket.Status.OPEN) | Q(assigned_to=user))
    return qs  # admin: sab tickets


class TicketListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return visible_tickets_for(self.request.user)

    def perform_create(self, serializer):
        user = self.request.user
        if user.role not in ("resident", "admin"):
            raise PermissionDenied("Sirf resident ya admin ticket bana sakte hain.")

        serializer.save(
            created_by=user,
            block=user.block,
            flat_number=user.flat_number,
        )


class TicketDetailAPIView(generics.RetrieveAPIView):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return visible_tickets_for(self.request.user)

@login_required(login_url="/login/")
def my_tickets_page(request):
    return render(request, "tickets/my_tickets.html")

@login_required(login_url="/login/")
def raise_ticket_page(request):
    categories = Category.objects.filter(is_active=True).order_by("name")
    return render(request,"tickets/raise_ticket.html",{"categories":categories})