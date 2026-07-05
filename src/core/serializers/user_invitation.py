from __future__ import annotations

from rest_framework import serializers

from accounts.models import UserInvitation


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

    def validate(self, attrs):
        if not attrs.get("email") and not attrs.get("user"):
            raise serializers.ValidationError(
                "An invitation must target either an email or an existing user."
            )
        return attrs
