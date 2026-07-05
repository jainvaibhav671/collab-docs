from __future__ import annotations

from rest_framework import mixins, viewsets

from core.models import AuditLog
from core.serializers import AuditLogSerializer


class AuditLogViewSet(
    viewsets.GenericViewSet,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
):
    serializer_class = AuditLogSerializer
    queryset = AuditLog.objects.all().order_by("-timestamp")
