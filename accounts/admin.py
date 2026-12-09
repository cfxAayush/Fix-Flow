from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "block", "flat_number", "is_staff")
    list_filter = ("role", "is_staff", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        ("Society Info", {"fields": ("role", "block", "flat_number", "phone")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Society Info", {"fields": ("role", "block", "flat_number", "phone")}),
    )
