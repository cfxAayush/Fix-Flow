from rest_framework import serializers
from .models import Ticket, Category, TicketRating, Announcement



class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id","name")

class TicketSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name",read_only=True)
    rating_score = serializers.SerializerMethodField()
    rating_comment = serializers.SerializerMethodField()

    class Meta:
        model = Ticket
        fields = (
             "id", "ticket_no", "title", "description", "photo",
            "category", "category_name", "priority", "status",
            "created_by", "assigned_to",
            "block", "flat_number", "resolution_note",
            "created_at", "updated_at", "resolved_at",
            "rating_score", "rating_comment",
        )

        read_only_fields = (            
            "id", "ticket_no", "status",
            "created_by", "assigned_to",
            "block", "flat_number", "resolution_note",
            "created_at", "updated_at", "resolved_at",
            "rating_score", "rating_comment",
        )

    def get_rating_score(self, obj):
        if hasattr(obj, "rating"):
            return obj.rating.score
        return None

    def get_rating_comment(self, obj):
        if hasattr(obj, "rating"):
            return obj.rating.comment
        return None

    def validate_category(self, value):
        if not value.is_active:
            raise serializers.ValidationError("This category is not active.")
        return value

    def validate_photo(self, value):
        if value and value.size > 1024 * 1024 * 5:
            raise serializers.ValidationError("Image size must be less than 5MB.")
        return value

class TicketRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketRating
        fields = ("id", "ticket", "rated_by", "score", "comment", "created_at")
        read_only_fields = ("id","ticket", "rated_by", "created_at")

    def validate_score(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Score must be between 1 and 5.")
        return value


class AnnouncementSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.username", read_only=True)

    class Meta:
        model = Announcement
        fields = (
            "id",
            "title",
            "body",
            "created_by",
            "created_by_name",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "created_by", "created_by_name", "created_at")
