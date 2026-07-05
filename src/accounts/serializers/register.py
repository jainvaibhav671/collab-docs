from typing import cast

from django.contrib.auth import get_user_model
from django.contrib.auth.models import UserManager
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "password", "email")
        extra_kwargs = {"password": {"write_only": True}}

    def validate_password(self, value):
        if len(value) < 8:
            msg = "Password must be at least 8 characters long."
            raise serializers.ValidationError(msg)
        return value

    def create(self, validated_data):
        return cast(UserManager, User.objects).create_user(**validated_data)
