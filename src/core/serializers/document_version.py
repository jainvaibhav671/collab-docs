from __future__ import annotations

from rest_framework import serializers

from core.models import DocumentVersion


class DocumentVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentVersion
        fields = "__all__"
        read_only_fields = ("saved_by", "saved_at", "version_number", "document")
        extra_kwargs = {"s3_path": {"required": False}}
