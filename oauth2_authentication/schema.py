from drf_spectacular.extensions import OpenApiAuthenticationExtension


class BearerOauth2AuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = 'oauth2_provider.contrib.rest_framework.OAuth2Authentication'
    name = 'BearerOAuth2Authentication'

    def get_security_definition(self, auto_schema):
        return {
            'type': 'http',
            'scheme': 'bearer',
        }


class BasicOauth2AuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = 'oauth2_authentication.authentication.CustomBasicAuthentication'
    name = 'BasicOAuth2Authentication'

    def get_security_definition(self, auto_schema):
        return {
            'type': 'http',
            'scheme': 'basic',
        }
