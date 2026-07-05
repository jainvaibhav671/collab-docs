import time

from django.http import JsonResponse
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken


class RequestLoggingMiddleware:
    """Logs method, path, status code and duration (ms) for every request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.perf_counter()
        response = self.get_response(request)
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(
            f"{request.method} {request.path} "
            f"{response.status_code} {elapsed_ms:.2f}ms"
        )
        return response


class JWTAuthMiddleware:
    """Protects /api/* routes (except public paths) behind JWT auth."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.public_prefixes = (
            "/api/auth",
            "/api/flights",
            "/api/schema",
            "/api/docs",
        )

    def __call__(self, request):
        path = request.path_info.rstrip("/")

        if path.startswith("/api/") and not path.startswith(self.public_prefixes):
            auth = JWTAuthentication()
            try:
                result = auth.authenticate(request)
            except InvalidToken:
                return JsonResponse(
                    {"detail": "Authentication credentials were not provided."},
                    status=401,
                )
            if result is None:
                return JsonResponse(
                    {"detail": "Authentication credentials were not provided."},
                    status=401,
                )
            user, _ = result
            request.user = user

        return self.get_response(request)
