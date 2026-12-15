from django.db.models import Q
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated

from .models import Ticket, Category, TicketRating, Announcement
from .serializers import TicketSerializer, TicketRatingSerializer, AnnouncementSerializer


from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsStaffOrAdmin , IsResident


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
        qs = visible_tickets_for(self.request.user)
        params = self.request.query_params

        status_value = (params.get("status") or "").strip()
        if status_value:
            qs = qs.filter(status=status_value)

        priority_value = (params.get("priority") or "").strip()
        if priority_value:
            qs = qs.filter(priority=priority_value)

        search = (params.get("q") or "").strip()
        if search:
            qs = qs.filter(
                Q(title__icontains=search)
                | Q(ticket_no__icontains=search)
                | Q(description__icontains=search)
            )

        # Demo seed tickets title "DEMO:" se start hote hain
        hide_demo = (params.get("hide_demo") or "").lower()
        if hide_demo in ("1", "true", "yes"):
            qs = qs.exclude(title__startswith="DEMO:")

        return qs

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

User = get_user_model()


class TicketAssignAPIView(APIView):
    permission_classes = [IsStaffOrAdmin]

    def post(self, request, pk):
        ticket = get_object_or_404(visible_tickets_for(request.user), pk=pk)

        assigned_to_id = request.data.get("assigned_to")
        if assigned_to_id is None:
            assignee = request.user  # staff khud ko assign kar le
        else:
            assignee = get_object_or_404(
                User, pk=assigned_to_id, role__in=("staff", "admin")
            )

        ticket.assigned_to = assignee
        if ticket.status == Ticket.Status.OPEN:
            ticket.status = Ticket.Status.ASSIGNED
        ticket.save(update_fields=["assigned_to", "status", "updated_at"])

        return Response(TicketSerializer(ticket).data, status=status.HTTP_200_OK)


# Ek status se kis status me ja sakte hain. Jis status ki key nahi hai (jaise RESOLVED), uske aage koi step nahi.
ALLOWED_TRANSITIONS = {
    Ticket.Status.ASSIGNED: [Ticket.Status.IN_PROGRESS],
    Ticket.Status.IN_PROGRESS: [Ticket.Status.RESOLVED],
}


class TicketStatusAPIView(APIView):
    permission_classes = [IsStaffOrAdmin]

    def post(self, request, pk):
        ticket = get_object_or_404(visible_tickets_for(request.user), pk=pk)

        # Staff sirf apne assigned ticket ka status badal sakta hai. Admin sab ka badal sakta hai.
        if request.user.role == "staff" and ticket.assigned_to != request.user:
            raise PermissionDenied("This ticket is not assigned to you.")

        new_status = request.data.get("status")
        allowed = ALLOWED_TRANSITIONS.get(ticket.status, [])
        if new_status not in allowed:
            return Response(
                {"error": f"This {ticket.status} Can't be changed to {new_status} !!"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if new_status == Ticket.Status.RESOLVED:
            note = (request.data.get("resolution_note") or "").strip()
            if not note:
                return Response(
                    {"error": "Resolve karne ke liye resolution note zaroori hai."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            ticket.resolution_note = note 
            ticket.resolved_at = timezone.now()

        ticket.status = new_status
        ticket.save(update_fields=["status", "resolution_note", "resolved_at", "updated_at"])

        return Response(TicketSerializer(ticket).data, status=status.HTTP_200_OK)

class TicketRateAPIView(APIView):
    permission_classes = [IsResident]

    def post(self, request, pk):
        ticket = get_object_or_404(visible_tickets_for(request.user), pk=pk)

        if ticket.status != Ticket.Status.RESOLVED:
            return Response(
                {"error": "Only resolved tickets can be rated."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if hasattr(ticket, "rating"):
            return Response(
                {"error": "This ticket has already been rated."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = TicketRatingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(ticket=ticket, rated_by=request.user)

        return Response(serializer.data, status=status.HTTP_201_CREATED)



class AnnouncementListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = AnnouncementSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Announcement.objects.filter(is_active=True).select_related("created_by")

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsStaffOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


@login_required(login_url="/login/")
def notices_page(request):
    return render(
        request,
        "tickets/notices.html",
        {"can_post": request.user.role in ("staff", "admin")},
    )


@login_required(login_url="/login/")
def my_tickets_page(request):
    return render(request, "tickets/my_tickets.html")


@login_required(login_url="/login/")
def raise_ticket_page(request):
    categories = Category.objects.filter(is_active=True).order_by("name")
    return render(request,"tickets/raise_ticket.html",{"categories":categories})

@login_required(login_url="/login/")
def staff_queue_page(request):
    if request.user.role not in ("staff", "admin"):
        return redirect("/dashboard/")
    return render(request, "tickets/staff_queue.html")

@login_required(login_url="/login/")
def staff_ticket_detail_page(request, pk):
    if request.user.role not in ("staff", "admin"):
        return redirect("/dashboard/")
    return render(request, "tickets/staff_ticket_detail.html", {"ticket_id": pk})

@login_required(login_url="/login/")
def resident_ticket_detail_page(request, pk):
    if request.user.role != "resident":
        return redirect("/dashboard/")
    return render(request, "tickets/resident_ticket_detail.html", {"ticket_id": pk})