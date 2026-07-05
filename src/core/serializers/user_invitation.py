from __future__ import annotations

from rest_framework import serializers

from core.models import UserInvitation


class UserInvitationSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserInvitation
        fields = "__all__"
        read_only_fields = (
            "invited_by",
            "invite_code",
            "status",
            "created_at",
            "updated_at",
        )
