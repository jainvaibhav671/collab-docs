from __future__ import annotations

from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from rest_framework.test import APIClient, APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

UserModel = get_user_model()


class BaseAPITestCase(APITestCase):
    """Shared helpers for authenticated DRF API tests.

    Auth on /api/* is header-based (Authorization: Bearer <token>); login/register
    only set a cookie, so tests mint a token directly the same way those views do.
    """

    def make_user(
        self,
        username: str = "user",
        password: str = "pw12345!x",
        email: str = "user@example.com",
    ) -> User:
        # create_user triggers the post_save signal that creates the UserData profile.
        return UserModel.objects.create_user(
            username=username, password=password, email=email
        )

    def mint_token(self, user: User) -> str:
        return str(RefreshToken.for_user(user).access_token)

    def client_for(self, user: User) -> APIClient:
        """A fresh authenticated client — use for multi-user permission checks."""
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.mint_token(user)}")
        return client

    def auth_as(self, user: User) -> None:
        """Authenticate the shared self.client as the given user."""
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.mint_token(user)}")
