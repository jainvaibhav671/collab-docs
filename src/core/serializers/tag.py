from __future__ import annotations

from rest_framework import serializers

from core.models import Tag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = "__all__"
        # Tags are attached to documents via the document `tags` action.
        read_only_fields = ("documents",)
