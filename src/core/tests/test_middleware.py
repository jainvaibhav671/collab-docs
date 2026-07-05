from __future__ import annotations

from unittest.mock import patch

from accounts.tests.base import BaseAPITestCase


class JWTAuthMiddlewareTests(BaseAPITestCase):
    def test_protected_route_without_token_401(self) -> None:
        resp = self.client.get("/api/workspaces/")
        self.assertEqual(resp.status_code, 401)

    def test_public_prefix_allowed_without_token(self) -> None:
        resp = self.client.get("/api/schema/")
        self.assertEqual(resp.status_code, 200)


class RequestLoggingMiddlewareTests(BaseAPITestCase):
    def test_logs_method_path_status_and_duration(self) -> None:
        with patch("builtins.print") as mock_print:
            self.client.get("/api/schema/")
        lines = [c.args[0] for c in mock_print.call_args_list if c.args]
        self.assertTrue(
            any(
                line.startswith("GET /api/schema/ 200") and line.endswith("ms")
                for line in lines
            ),
            msg=f"no matching log line in {lines}",
        )
