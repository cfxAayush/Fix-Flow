from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from tickets.models import Category, Ticket, TicketRating

User = get_user_model()


class Command(BaseCommand):
    help = "Create demo users, categories, tickets, and ratings."

    def handle(self, *args, **options):
        self.stdout.write("Seed started.")

        users = [
            {"username": "demo_admin", "role": "admin"},
            {"username": "staff1", "role": "staff"},
            {"username": "staff2", "role": "staff"},
            {"username": "resident_a101", "role": "resident", "block": "A", "flat_number": "101"},
            {"username": "resident_a102", "role": "resident", "block": "A", "flat_number": "102"},
            {"username": "resident_b201", "role": "resident", "block": "B", "flat_number": "201"},
        ]

        for item in users:
            username = item["username"]
            if User.objects.filter(username=username).exists():
                self.stdout.write(f"{username} already exists.")
                continue

            User.objects.create_user(
                username=username,
                password="Demo@12345",
                role=item["role"],
                block=item.get("block", ""),
                flat_number=item.get("flat_number", ""),
            )
            self.stdout.write(f"Created {username}.")
            
        categories = ["Plumbing", "Electrical", "Cleaning", "Lift", "Other"]
        for name in categories:
            Category.objects.get_or_create(name=name, defaults={"is_active": True})
        self.stdout.write("Categories done.")

        if Ticket.objects.filter(title__startswith="DEMO:").exists():
            self.stdout.write("Demo tickets already exist.")
        else:
            resident1 = User.objects.get(username="resident_a101")
            resident2 = User.objects.get(username="resident_a102")
            resident3 = User.objects.get(username="resident_b201")
            staff1 = User.objects.get(username="staff1")
            staff2 = User.objects.get(username="staff2")

            plumbing = Category.objects.get(name="Plumbing")
            electrical = Category.objects.get(name="Electrical")
            cleaning = Category.objects.get(name="Cleaning")
            lift = Category.objects.get(name="Lift")

            demo_tickets = [
                {"title": "DEMO: Kitchen tap leak", "category": plumbing, "created_by": resident1, "priority": "high", "status": "open"},
                {"title": "DEMO: Corridor light", "category": electrical, "created_by": resident2, "priority": "medium", "status": "open"},
                {"title": "DEMO: Lift not working", "category": lift, "created_by": resident3, "priority": "high", "status": "assigned", "assigned_to": staff1},
                {"title": "DEMO: Water tank cleaning", "category": cleaning, "created_by": resident1, "priority": "low", "status": "assigned", "assigned_to": staff2},
                {"title": "DEMO: Switch board spark", "category": electrical, "created_by": resident2, "priority": "high", "status": "in_progress", "assigned_to": staff1},
                {"title": "DEMO: Garbage chute smell", "category": cleaning, "created_by": resident3, "priority": "medium", "status": "in_progress", "assigned_to": staff2},
                {"title": "DEMO: Bathroom washer", "category": plumbing, "created_by": resident1, "priority": "medium", "status": "resolved", "assigned_to": staff1, "resolution_note": "Washer replaced."},
                {"title": "DEMO: Parking light", "category": electrical, "created_by": resident2, "priority": "low", "status": "resolved", "assigned_to": staff2, "resolution_note": "Bulb replaced."},
            ]

            for item in demo_tickets:
                resident = item["created_by"]
                ticket = Ticket(
                    title=item["title"],
                    description=item["title"],
                    category=item["category"],
                    priority=item["priority"],
                    status=item["status"],
                    created_by=resident,
                    assigned_to=item.get("assigned_to"),
                    block=resident.block,
                    flat_number=resident.flat_number,
                    resolution_note=item.get("resolution_note", ""),
                )
                if item["status"] == "resolved":
                    ticket.resolved_at = timezone.now()
                ticket.save()

            self.stdout.write("Demo tickets created.")

        demo_ratings = [
            {"title": "DEMO: Bathroom washer", "score": 5, "comment": "Work done well."},
            {"title": "DEMO: Parking light", "score": 4, "comment": "Fixed the same day."},
        ]

        for item in demo_ratings:
            ticket = Ticket.objects.get(title=item["title"])
            if hasattr(ticket, "rating"):
                self.stdout.write(f"{ticket.ticket_no} already rated.")
                continue

            TicketRating.objects.create(
                ticket=ticket,
                rated_by=ticket.created_by,
                score=item["score"],
                comment=item["comment"],
            )
            self.stdout.write(f"Rated {ticket.ticket_no}.")

        self.stdout.write("Ratings done.")
        self.stdout.write("Users done.")