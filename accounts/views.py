from django.contrib.auth import authenticate, login as django_login, logout as django_logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegisterSerializer

User = get_user_model()


def home(request):
    if request.user.is_authenticated:
        return redirect("/dashboard/")
    return redirect("/login/")




@method_decorator(csrf_protect, name="dispatch")
class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "role": user.role,
            },
            status=status.HTTP_201_CREATED,
        )


@method_decorator(csrf_protect, name="dispatch")
class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"detail": "username and password are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate(request, username=username, password=password)
        if user is None:
            return Response(
                {"detail": "Invalid credentials"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        django_login(request, user)
        return Response(
            {"detail": "login successful", "username": user.username, "role": user.role},
            status=status.HTTP_200_OK,
        )


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        django_logout(request)
        return Response({"detail": "logout successful"}, status=status.HTTP_200_OK)


class MeAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "id": request.user.id,
                "username": request.user.username,
                "email": request.user.email,
                "role": request.user.role,
                "block": request.user.block,
                "flat_number": request.user.flat_number,
                "phone": request.user.phone,
            },
            status=status.HTTP_200_OK,
        )




def login_page(request):
    return render(request, "accounts/login.html")

def register_page(request):
    return render(request, "accounts/register.html")


def help_page(request):
    return render(request, "help.html")



@login_required(login_url="/login/")
def dashboard_page(request):
    from tickets.models import Announcement, Ticket
    from tickets.views import visible_tickets_for

    user = request.user
    tickets = visible_tickets_for(user)
    status_counts = tickets.aggregate(
        total=Count("id"),
        open=Count("id", filter=Q(status=Ticket.Status.OPEN)),
        in_progress=Count("id", filter=Q(status=Ticket.Status.IN_PROGRESS)),
        resolved=Count("id", filter=Q(status=Ticket.Status.RESOLVED)),
    )
    recent_tickets = tickets.select_related("category").order_by("-created_at")[:5]

    notices = []
    if user.role == "resident":
        notices = list(
            Announcement.objects.filter(is_active=True).order_by("-created_at")[:3]
        )

    detail_prefix = "/my-tickets/" if user.role == "resident" else "/staff/ticket/"

    return render(
        request,
        "accounts/dashboard.html",
        {
            "stats": status_counts,
            "recent_tickets": recent_tickets,
            "notices": notices,
            "detail_prefix": detail_prefix,
        },
    )

