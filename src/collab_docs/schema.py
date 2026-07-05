"""Shared OpenAPI path-parameter definitions for the nested routes.

drf-spectacular can't infer the type of nested-router path params (e.g.
``workspace_pk``) because they aren't fields on the child model, so it defaults
them to ``string``. Declaring them here as UUID keeps the schema accurate.
"""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter

WORKSPACE_PK = OpenApiParameter(
    "workspace_pk",
    OpenApiTypes.UUID,
    OpenApiParameter.PATH,
    description="UUID of the parent workspace.",
)

DOCUMENT_PK = OpenApiParameter(
    "document_pk",
    OpenApiTypes.UUID,
    OpenApiParameter.PATH,
    description="UUID of the parent document.",
)
