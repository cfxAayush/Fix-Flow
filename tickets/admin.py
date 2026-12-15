from django.contrib import admin
from .models import Category, Ticket, TicketRating, Announcement



@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "ticket_no", "title", "category", "priority",
        "status", "created_by", "assigned_to", "created_at",
    )
    list_filter = ("status", "priority", "category")
    search_fields = ("ticket_no", "title", "flat_number")
    readonly_fields = ("ticket_no", "created_at", "updated_at")

@admin.register(TicketRating)
class TicketRatingAdmin(admin.ModelAdmin):
    list_display = ("ticket", "rated_by", "score", "created_at")
    list_filter = ("score",)
    search_fields = ("ticket__ticket_no", "rated_by__username", "comment")
    readonly_fields = ("created_at",)


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "created_by", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("title", "body", "created_by__username")
    readonly_fields = ("created_at",)
