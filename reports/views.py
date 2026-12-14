from django.db.models import Avg, Count, Q
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole
from tickets.models import Ticket, TicketRating

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

# Create your views here.

class ReportSummaryAPIView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        counts = Ticket.objects.aggregate(
            total = Count("id"),
            open = Count("id", filter = Q(status = "open")),
            assigned = Count("id",filter = Q(status = "assigned")),
            in_progress = Count("id",filter = Q(status = "in_progress")),
            resolved = Count("id",filter = Q(status = "resolved")),
        )
        avg = TicketRating.objects.aggregate(avg = Avg("score"))["avg"]


        return Response({
            "total": counts["total"],
            "open": counts["open"],
            "assigned": counts["assigned"],
            "in_progress": counts["in_progress"],
            "resolved": counts["resolved"],
            "avg_rating": round(avg,2) if avg is not None else None
        })


@login_required(login_url="/login/")
def report_page(request):
    if request.user.role != "admin":
        return redirect("/dashboard/")
    return render(request, "reports/summary.html")