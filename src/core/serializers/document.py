from __future__ import annotations

from rest_framework import serializers

from core.models import Document


class DocumentSerializer(serializers.ModelSerializer):
    latest_version = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = "__all__"
        read_only_fields = ("created_by", "workspace", "created_at", "updated_at")

    def get_latest_version(self, obj: Document) -> dict | None:
        latest = obj.versions.order_by("-version_number").first()
        if latest is None:
            return None
        from core.serializers.document_version import DocumentVersionSerializer

        return DocumentVersionSerializer(latest).data
