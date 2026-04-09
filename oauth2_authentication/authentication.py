from oauth2_provider.models import get_application_model
from rest_framework.authentication import BasicAuthentication
from rest_framework.exceptions import AuthenticationFailed

Application = get_application_model()


class CustomBasicAuthentication(BasicAuthentication):
    def authenticate_credentials(self, username, password, request=None):
        """
        Authenticate the userid and password against the request.
        """
        if username is None or password is None:
            return None

        # Authenticate the client using client_id and client_secret
        try:
            application = Application.objects.get(client_id=username, plain_client_secret=password)
        except Exception as ex:
            print('Error oauth authentication:', ex)
            raise AuthenticationFailed('Invalid client credentials.')

        return application, None

    def authenticate_header(self, request):
        """
        Return a 401 response with a custom message in the WWW-Authenticate header.
        """
        return 'Basic realm="OAuth2 - Please use your client_id and client_secret"'
