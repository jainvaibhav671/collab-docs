from __future__ import annotations

from rest_framework import serializers

from core.models import Tag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = "__all__"
        # Tags are attached to documents via the document `tags` action.
        read_only_fields = ("documents",)


class AssignTagsSerializer(serializers.Serializer):
    """Request body for the document `tags` action: attach tags by id and/or name."""

    tag_ids = serializers.ListField(
        child=serializers.UUIDField(), required=False, default=list
    )
    names = serializers.ListField(
        child=serializers.CharField(), required=False, default=list
    )


class DocumentSummarySerializer(serializers.Serializer):
    """Response shape for the document `summary` action."""

    id = serializers.UUIDField()
    title = serializers.CharField()
    status = serializers.CharField()
    version_count = serializers.IntegerField()
    comment_count = serializers.IntegerField()
    member_count = serializers.IntegerField()
    tag_count = serializers.IntegerField()
