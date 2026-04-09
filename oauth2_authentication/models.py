from django.db import models
from oauth2_provider.models import (
    AbstractApplication, AbstractRefreshToken, AbstractAccessToken, AbstractGrant, AbstractIDToken
)
from datetime import timedelta
from django.utils import timezone


class CustomRefreshToken(AbstractRefreshToken):
    expires = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.pk:  # If the object is being created
            self.expires = timezone.now() + timedelta(weeks=2)  # Set expiration time to 2 weeks from now
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'oauth2_provider_refreshtoken'


class CustomAccessToken(AbstractAccessToken):
    class Meta:
        db_table = 'oauth2_provider_accesstoken'


class CustomIDToken(AbstractIDToken):

    class Meta:
        db_table = 'oauth2_provider_idtoken'


class CustomGrant(AbstractGrant):
    class Meta:
        db_table = 'oauth2_provider_grant'


class CustomApplication(AbstractApplication):
    app_uri = models.TextField(
        blank=True,
    )
    scope = models.CharField(max_length=500, blank=True, null=True)
    plain_client_secret = models.CharField(max_length=500, blank=True)

    # Override the save method to store the client_secret in plaintext
    def save(self, *args, **kwargs):
        # Only set plain_client_secret when creating a new instance
        if not self.pk:
            self.plain_client_secret = self.client_secret
        super().save(*args, **kwargs)

    # Add a method to retrieve the client_secret
    def get_client_secret(self):
        return self.plain_client_secret

    class Meta:
        db_table = 'oauth2_provider_application'
