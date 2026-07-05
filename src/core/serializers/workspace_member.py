from __future__ import annotations

from rest_framework import serializers

from accounts.models import WorkspaceMember


class WorkspaceMemberSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = WorkspaceMember
        fields = "__all__"
        read_only_fields = ("joined_at", "workspace")
