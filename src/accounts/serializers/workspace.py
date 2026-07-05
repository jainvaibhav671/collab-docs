from __future__ import annotations

from rest_framework import serializers

from accounts.models import Workspace


class WorkspaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = "__all__"
        # is_active / is_deleted are soft-delete state managed by the server
        # (via the DELETE endpoint), never set from a client payload.
        read_only_fields = (
            "owner",
            "created_at",
            "updated_at",
            "is_active",
            "is_deleted",
        )
