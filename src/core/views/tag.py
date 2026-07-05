from __future__ import annotations

from rest_framework import viewsets

from core.models import Tag
from core.serializers import TagSerializer


class TagViewSet(viewsets.ModelViewSet):
    serializer_class = TagSerializer
    queryset = Tag.objects.all()
