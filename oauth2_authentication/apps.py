from django.apps import AppConfig


class Oauth2AuthenticationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'oauth2_authentication'

    def ready(self):
        import oauth2_authentication.schema  # noqa: E402