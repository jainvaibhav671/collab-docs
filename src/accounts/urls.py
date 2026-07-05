from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedDefaultRouter

from accounts.views import (
    UserInvitationViewSet,
    WorkspaceMemberViewSet,
    WorkspaceViewSet,
)

router = DefaultRouter()
router.register("workspaces", WorkspaceViewSet, basename="workspace")
router.register("invitations", UserInvitationViewSet, basename="invitation")

# Workspace members nested under a workspace: /workspaces/{workspace_pk}/members/
workspaces_router = NestedDefaultRouter(router, "workspaces", lookup="workspace")
workspaces_router.register(
    "members", WorkspaceMemberViewSet, basename="workspace-members"
)

urlpatterns = router.urls + workspaces_router.urls
