from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedDefaultRouter

from accounts.views import (
    LoginView,
    RegisterView,
    UserDataViewSet,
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

me_view = UserDataViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update"}
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("me/", me_view, name="me"),
    *router.urls,
    *workspaces_router.urls,
]
