from django.apps import AppConfig


class AuthConfig(AppConfig):
    name = "auth"
    label = "accounts"

    def ready(self):
        import auth.signals  # noqa: F401
