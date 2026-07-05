from __future__ import annotations

from rest_framework import serializers

from accounts.models import Workspace


class WorkspaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = "__all__"
        read_only_fields = ("owner", "created_at", "updated_at")

    def validate(self, attrs):
        if self.instance is None:
            request = self.context.get("request")
            user = getattr(request, "user", None) if request else None
            if user and user.is_authenticated:
                if Workspace.objects.filter(owner=user, is_deleted=False).exists():
                    raise serializers.ValidationError(
                        "User already owns a workspace."
                    )
        return attrs
