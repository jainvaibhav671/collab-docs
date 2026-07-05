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
    queryset = AuditLog.objects.select_related("actor").order_by("-timestamp")

    def get_queryset(self):
        qs = super().get_queryset()
        params = self.request.query_params
        if actions := params.getlist("action"):
            qs = qs.filter(action__in=actions)
        if model_name := params.get("model_name"):
            qs = qs.filter(model_name__icontains=model_name)
        if object_id := params.get("object_id"):
            qs = qs.filter(object_id=object_id)
        if after := params.get("after"):
            qs = qs.filter(timestamp__gte=after)
        if before := params.get("before"):
            qs = qs.filter(timestamp__lte=before)
        return qs
