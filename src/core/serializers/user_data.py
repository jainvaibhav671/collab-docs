from __future__ import annotations

from rest_framework import serializers

from core.models import UserData


class UserDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserData
        fields = "__all__"
        read_only_fields = ("user",)
