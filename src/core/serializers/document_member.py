from __future__ import annotations

from rest_framework import serializers

from core.models import DocumentMember


class DocumentMemberSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = DocumentMember
        fields = "__all__"
        read_only_fields = ("joined_at", "document")
