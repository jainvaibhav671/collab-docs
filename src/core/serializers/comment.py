from __future__ import annotations

from typing import Any

from rest_framework import serializers

from core.models import Comment


class CommentSerializer(serializers.ModelSerializer):
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = "__all__"
        read_only_fields = ("author", "document", "created_at")

    def validate_content(self, value: str) -> str:
        if not value.strip():
            raise serializers.ValidationError("Comment content cannot be empty.")
        return value

    def get_replies(self, obj: Comment) -> Any:
        children = obj.replies.all()
        return CommentSerializer(children, many=True).data
