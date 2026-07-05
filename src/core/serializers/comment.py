from __future__ import annotations

from typing import Any

from rest_framework import serializers

from core.models import Comment


class CommentSerializer(serializers.ModelSerializer):
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = "__all__"
        read_only_fields = ("author", "created_at")

    def get_replies(self, obj: Comment) -> Any:
        children = obj.replies.all()
        return CommentSerializer(children, many=True).data
