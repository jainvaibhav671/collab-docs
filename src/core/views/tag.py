from __future__ import annotations

from django.db.models import Count
from rest_framework import viewsets

from core.models import Tag
from core.serializers import TagSerializer


class TagViewSet(viewsets.ModelViewSet):
    """CRUD for tags. POST /api/tags/ creates a tag; tags are attached to a
    document via DocumentViewSet's `tags` action."""

    serializer_class = TagSerializer
    # annotate each tag with how many documents reference it.
    queryset = Tag.objects.annotate(document_count=Count("documents"))

    def get_queryset(self):
        qs = super().get_queryset()
        if name := self.request.query_params.get("name"):
            qs = qs.filter(name__icontains=name)
        return qs
