from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedDefaultRouter

from accounts.urls import router as accounts_router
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
)

router = DefaultRouter()
router.register("tags", TagViewSet, basename="tag")
router.register("audit-logs", AuditLogViewSet, basename="auditlog")

# Documents are nested under the accounts-owned `workspaces` resource:
# /workspaces/{workspace_pk}/documents/
documents_router = NestedDefaultRouter(accounts_router, "workspaces", lookup="workspace")
documents_router.register("documents", DocumentViewSet, basename="workspace-documents")

nested_documents_router = NestedDefaultRouter(
    documents_router, "documents", lookup="document"
)
nested_documents_router.register(
    "versions", DocumentVersionViewSet, basename="document-versions"
)
nested_documents_router.register(
    "comments", CommentViewSet, basename="document-comments"
)
nested_documents_router.register(
    "members", DocumentMemberViewSet, basename="document-members"
)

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
    path("", include(documents_router.urls)),
    path("", include(nested_documents_router.urls)),
]
