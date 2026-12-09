from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "username",
            "email",
            "password",
            "block",
            "flat_number",
            "phone",
        )

    def create(self, validated_data):
        # Resident hi self-register kare (business rule)
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            password=validated_data["password"],
            role=User.Role.RESIDENT,
            block=validated_data.get("block", ""),
            flat_number=validated_data.get("flat_number", ""),
            phone=validated_data.get("phone", ""),
        )
        return user
