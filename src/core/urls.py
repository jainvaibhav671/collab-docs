from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedDefaultRouter

from core.views import (
    AuditLogViewSet,
    CommentViewSet,
    DocumentMemberViewSet,
    DocumentVersionViewSet,
    DocumentViewSet,
    LoginView,
    RegisterView,
    TagViewSet,
    UserDataViewSet,
    UserInvitationViewSet,
    WorkspaceMemberViewSet,
    WorkspaceViewSet,
)

router = DefaultRouter()
router.register("workspaces", WorkspaceViewSet, basename="workspace")
router.register("tags", TagViewSet, basename="tag")
router.register("audit-logs", AuditLogViewSet, basename="auditlog")
router.register("invitations", UserInvitationViewSet, basename="invitation")

workspaces_router = NestedDefaultRouter(router, "workspaces", lookup="workspace")
workspaces_router.register("documents", DocumentViewSet, basename="workspace-documents")
workspaces_router.register(
    "members", WorkspaceMemberViewSet, basename="workspace-members"
)

documents_router = NestedDefaultRouter(
    workspaces_router, "documents", lookup="document"
)
documents_router.register(
    "versions", DocumentVersionViewSet, basename="document-versions"
)
documents_router.register("comments", CommentViewSet, basename="document-comments")
documents_router.register("members", DocumentMemberViewSet, basename="document-members")

me_view = UserDataViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update"}
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path("me/", me_view, name="me"),
    path("", include(router.urls)),
    path("", include(workspaces_router.urls)),
    path("", include(documents_router.urls)),
]
