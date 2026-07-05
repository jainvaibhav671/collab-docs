from __future__ import annotations

from accounts.models import UserData
from accounts.tests.base import BaseAPITestCase, UserModel

REGISTER_URL = "/api/auth/register/"
LOGIN_URL = "/api/auth/login/"
ME_URL = "/api/me/"


class RegisterTests(BaseAPITestCase):
    def test_register_success(self) -> None:
        resp = self.client.post(
            REGISTER_URL,
            {"username": "alice", "password": "pw12345!x", "email": "a@example.com"},
            format="json",
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.json(), {"username": "alice", "phone": ""})
        self.assertIn("access_token", resp.cookies)
        user = UserModel.objects.get(username="alice")
        # profile auto-created by the post_save signal
        self.assertTrue(UserData.objects.filter(user=user).exists())

    def test_register_short_password_400(self) -> None:
        resp = self.client.post(
            REGISTER_URL,
            {"username": "bob", "password": "short", "email": "b@example.com"},
            format="json",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("password", resp.json())

    def test_register_missing_email_400(self) -> None:
        resp = self.client.post(
            REGISTER_URL,
            {"username": "carol", "password": "pw12345!x"},
            format="json",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("email", resp.json())

    def test_register_duplicate_username_400(self) -> None:
        self.make_user(username="dave")
        resp = self.client.post(
            REGISTER_URL,
            {"username": "dave", "password": "pw12345!x", "email": "d@example.com"},
            format="json",
        )
        self.assertEqual(resp.status_code, 400)


class LoginTests(BaseAPITestCase):
    def test_login_success(self) -> None:
        self.make_user(username="erin", password="pw12345!x")
        resp = self.client.post(
            LOGIN_URL, {"username": "erin", "password": "pw12345!x"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("access_token", resp.cookies)

    def test_login_invalid_credentials_401(self) -> None:
        self.make_user(username="frank", password="pw12345!x")
        resp = self.client.post(
            LOGIN_URL, {"username": "frank", "password": "wrong"}, format="json"
        )
        self.assertEqual(resp.status_code, 401)

    def test_login_missing_fields_400(self) -> None:
        resp = self.client.post(LOGIN_URL, {"username": "x"}, format="json")
        self.assertEqual(resp.status_code, 400)


class MeTests(BaseAPITestCase):
    def test_me_requires_auth(self) -> None:
        resp = self.client.get(ME_URL)
        self.assertEqual(resp.status_code, 401)

    def test_me_get_authenticated(self) -> None:
        user = self.make_user(username="grace")
        self.auth_as(user)
        resp = self.client.get(ME_URL)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["user"], user.id)

    def test_me_patch_updates_phone(self) -> None:
        user = self.make_user(username="heidi")
        self.auth_as(user)
        resp = self.client.patch(ME_URL, {"phone": "1234567890"}, format="json")
        self.assertEqual(resp.status_code, 200)
        user.profile.refresh_from_db()
        self.assertEqual(user.profile.phone, "1234567890")


class ProfileSignalTests(BaseAPITestCase):
    def test_user_creation_creates_profile(self) -> None:
        user = self.make_user(username="ivan")
        self.assertTrue(hasattr(user, "profile"))
        self.assertIsInstance(user.profile, UserData)
