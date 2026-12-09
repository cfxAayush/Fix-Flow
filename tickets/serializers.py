from rest_framework import serializers
from .models import Ticket , Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id","name")

class TicketSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name",read_only=True)

    class Meta:
        model = Ticket
        fields = (
             "id", "ticket_no", "title", "description", "photo",
            "category", "category_name", "priority", "status",
            "created_by", "assigned_to",
            "block", "flat_number", "resolution_note",
            "created_at", "updated_at", "resolved_at",
        )

        read_only_fields = (            
            "id", "ticket_no", "status",
            "created_by", "assigned_to",
            "block", "flat_number", "resolution_note",
            "created_at", "updated_at", "resolved_at",
        )

    def validate_category(self, value):
        if not value.is_active:
            raise serializers.ValidationError("This category is not active.")
        return value