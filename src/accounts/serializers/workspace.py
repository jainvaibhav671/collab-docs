from __future__ import annotations

from rest_framework import serializers

from accounts.models import Workspace


class WorkspaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = "__all__"
        read_only_fields = ("owner", "created_at", "updated_at")
