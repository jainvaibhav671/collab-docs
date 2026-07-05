from __future__ import annotations

from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.reverse import reverse


@extend_schema(exclude=True)
@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request: Request, format=None) -> Response:
    """A single index of every API endpoint.

    The two apps each expose a DefaultRouter, and documents/comments/versions/
    members are nested routes that never surface in a router's own root — so this
    view lists them all in one place. Nested routes are shown as path templates
    (their parent ids must be filled in).
    """

    def named(name: str) -> str:
        return reverse(name, request=request, format=format)

    base = request.build_absolute_uri("/api")

    return Response(
        {
            "auth": {
                "register": named("auth-register"),
                "login": named("auth-login"),
                "me": named("me"),
            },
            "workspaces": named("workspace-list"),
            "workspace-members": f"{base}/workspaces/{{workspace_pk}}/members/",
            "invitations": named("invitation-list"),
            "tags": named("tag-list"),
            "audit-logs": named("auditlog-list"),
            "documents": f"{base}/workspaces/{{workspace_pk}}/documents/",
            "document-detail": f"{base}/workspaces/{{workspace_pk}}/documents/{{id}}/",
            "document-summary": f"{base}/workspaces/{{workspace_pk}}/documents/{{id}}/summary/",
            "document-tags": f"{base}/workspaces/{{workspace_pk}}/documents/{{id}}/tags/",
            "document-versions": f"{base}/workspaces/{{workspace_pk}}/documents/{{document_pk}}/versions/",
            "document-comments": f"{base}/workspaces/{{workspace_pk}}/documents/{{document_pk}}/comments/",
            "document-members": f"{base}/workspaces/{{workspace_pk}}/documents/{{document_pk}}/members/",
            "schema": named("schema"),
            "docs": named("swagger-ui"),
        }
    )
