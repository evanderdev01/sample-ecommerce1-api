import ast
import json

import pytz
import requests
from decouple import config
from django.http import HttpResponse
from drf_spectacular.utils import extend_schema, OpenApiExample
from oauth2_provider.signals import app_authorized
from oauth2_provider.views import ApplicationRegistration, ApplicationUpdate, TokenView
from oauth2_provider.models import get_refresh_token_model
from rest_framework.decorators import action as decorator_action
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import GenericViewSet
from rest_framework.response import Response
from rest_framework import status

from oauth2_authentication.authentication import CustomBasicAuthentication
from oauth2_authentication.forms import CustomOAuth2ApplicationUpdateForm, CustomOAuth2ApplicationRegisterForm
from oauth2_provider.models import get_application_model
from oauth2_authentication.serializers import (
    OAuth2ClientTokenSerializer, OAuth2ClientRegisterURISerializer, Oauth2AuthorizeSerializer,
    OAuth2ClientTokenRefreshSerializer
)
import urllib.parse
from django.utils.decorators import method_decorator
from django.views.decorators.debug import sensitive_post_parameters

from oauth2_authentication.utils.utils import extract_basic_auth_credentials
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Authentication'])
class OAuthViewSet(GenericViewSet):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_serializer_class(self):
        if self.action == 'authorize':
            return Oauth2AuthorizeSerializer

    @extend_schema(methods=['GET'], summary='Get Authentication Application',
                   description='Get Authentication Application',
                   responses=OAuth2ClientRegisterURISerializer)
    @decorator_action(detail=False, methods=['get'])
    def register(self, request):
        return Response(data={'oauth_applications_uri': config('BASE_URI') + "/o/applications/"})

    @extend_schema(methods=['POST'], summary='Get Authentication Code',
                   description="""
When requesting a token to be issued, the code used can not be reused and expires one minute after the code is issued.

To receive an access token, you must request a cotton access code. The access code is used if the client is in the 
form of a Web application.""",
                   examples=[
                       OpenApiExample(
                           name='Oauth authorize',
                           value={
                               'client_id': 'your_client_id',
                               'response_type': 'code',
                           },
                           request_only=True,
                       ),
                       OpenApiExample(
                           name='Oauth authorize response',
                           value={
                               "authorization_url": "string"
                           },
                           response_only=True,
                       )
                   ], )
    @decorator_action(detail=False, methods=['post'])
    def authorize(self, request):
        try:
            authorization_url = config('BASE_URI') + '/o/authorize/?'
            data = request.data
            params_serializer = Oauth2AuthorizeSerializer(data=data)
            params_serializer.is_valid(raise_exception=True)
            oauth_app_obj = get_application_model().objects.get(
                client_id=params_serializer.validated_data['client_id'])
            params_serializer.validated_data['redirect_uri'] = oauth_app_obj.redirect_uris
            params_serializer.validated_data['scope'] = ' '.join(ast.literal_eval(oauth_app_obj.scope))
            authorization_url += urllib.parse.urlencode(params_serializer.validated_data)
            return Response(data={"authorization_url": authorization_url}, status=status.HTTP_200_OK)
        except Exception as ex:
            print(ex)
            return base_response_error(message="Invalid client", status=status.HTTP_401_UNAUTHORIZED)


@extend_schema(tags=['Authentication'])
class OAuthTokenViewSet(GenericViewSet):
    permission_classes = [AllowAny]
    authentication_classes = [CustomBasicAuthentication]

    def get_serializer_class(self):
        if self.action == 'token':
            return OAuth2ClientTokenSerializer
        elif self.action == 'refresh':
            return OAuth2ClientTokenRefreshSerializer

    @extend_schema(methods=['POST'], summary='Get Access Token',
                   description='''You can get a user token to actually call up the API using the issued 
authentication code.

access_token: This is the approach token used by clients to access the resource server. \n
refresh_token: This token is used to reissue after the approach token expires. \n
    Header: Authorization: Basic {base64_encode({client_id}:{client_secret})}

    client_id: Enter the client_id of the app created in the developer center.
    client_secret: Enter the client_secret for the app created at the developer center.''',
                   examples=[
                       OpenApiExample(
                           # name='Example',
                           name='Get Access Token',
                           value={
                               'grant_type': 'authorization_code',
                               'code': 'WqsoBTXelDmvARwZ1E4KHju3orJVzx',
                           },
                           request_only=True,
                       ),
                       OpenApiExample(
                           name='Get Access Token response',
                           value={
                               "access_token": "0wGk8JrjaBc0i7xgAE05pv6e1yneuV",
                               "expires_at": "2024-08-14T15:49:50+0900",
                               "refresh_token": "T4ilIPnWT9u26WRG0rQB3RKnDIWHL7",
                               "refresh_token_expires_at": "2024-08-28T13:49:50+0900",
                               "client_id": "v3CmOVoGqVGqfS03zrCgDewcnATeV4xRRG4YYi4F",
                               "mall_id": "mall1",
                               "user_id": 1,
                               "scopes": [
                                   "read_product",
                                   "write_product",
                                   "read_category",
                                   "write_category",
                               ],
                               "issued_at": "2024-08-14 04:49:50.387549+00:00"
                           },
                           response_only=True,
                       )
                   ],
                   )
    @decorator_action(detail=False, methods=['post'])
    def token(self, request):
        data = request.data
        serializer = self.get_serializer(data=data)
        if not serializer.is_valid():
            errors = serializer.errors
            if errors:
                error_message = list(errors.values())[0][0]
                return base_response_error(message=error_message, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            else:
                return base_response_error(message="invalid_request", status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            headers = {
                'Authorization': dict(request.headers).get('Authorization'),
                'Content-Type': 'application/x-www-form-urlencoded'
            }

            request_url = config('BASE_URI') + '/o/token/'

            response = requests.post(url=request_url, headers=headers, data=serializer.validated_data)

            if response.status_code == 200:
                data = response.json()
                return Response(data=data)
            else:
                if 'error' in response.json():
                    return base_response_error(message=response.json()['error'], status=response.status_code)
                return base_response_error(message="invalid_grant", status=response.status_code)
        except Exception as ex:
            print("Error obtain token:", ex)
            return base_response_error(message="invalid_grant", status=status.HTTP_401_UNAUTHORIZED)

    @extend_schema(methods=['POST'], summary='Get Access Token using refresh token',
                   description='''The approach token is unavailable after two hours after issued. After the approach 
token has expired, it must be reissued before the resource server can be accessed. If you have already received the 
approach token, you can re-issue it using refresh_token.

The refresh token is valid for two weeks. If you request it before refresh token is finished, it is returned with 
the updated access token. You can not use the old refresh token after it has expired.


access_token: Used as access token when clients access resource servers. \n

refresh_token: This token is used to reissue after the approach token expires. \n
    Header: Authorization: Basic {base64_encode({client_id}:{client_secret})} \n
    client_id: Enter the client_id of the app created in the developer center.
    client_secret: Enter the client_secret for the app created at the developer center.''',
                   examples=[
                       OpenApiExample(
                           name='Get Access Token using refresh token',
                           value={
                               'grant_type': 'refresh_token',
                               'refresh_token': 'WqsoBTXelDmvARwZ1E4KHju3orJVzx',
                           },
                           request_only=True,
                       ),
                       OpenApiExample(
                           name='Get Access Token using refresh token response',
                           value={
                               "access_token": "0wGk8JrjaBc0i7xgAE05pv6e1yneuV",
                               "expires_at": "2024-08-14T15:49:50+0900",
                               "refresh_token": "T4ilIPnWT9u26WRG0rQB3RKnDIWHL7",
                               "refresh_token_expires_at": "2024-08-28T13:49:50+0900",
                               "client_id": "v3CmOVoGqVGqfS03zrCgDewcnATeV4xRRG4YYi4F",
                               "mall_id": "mall1",
                               "user_id": 1,
                               "scopes": [
                                   "read_product",
                                   "write_product",
                                   "read_category",
                                   "write_category",
                               ],
                               "issued_at": "2024-08-14 04:49:50.387549+00:00"
                           },
                           response_only=True,
                       )
                   ],
                   )
    @decorator_action(detail=False, methods=['post'], name='refresh')
    def refresh(self, request):
        data = request.data
        serializer = self.get_serializer(data=data)
        if not serializer.is_valid():
            errors = serializer.errors
            if errors:
                error_message = list(errors.values())[0][0]
                return base_response_error(message=error_message, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            else:
                return base_response_error(message="invalid_request", status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:

            headers = {
                'Authorization': dict(request.headers).get('Authorization'),
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            request_url = config('BASE_URI') + '/o/token/'
            response = requests.post(url=request_url, headers=headers, data=serializer.validated_data)

            if response.status_code == 200:
                data = response.json()

                return Response(data=data)
            else:
                return base_response_error(message="invalid_client", status=response.status_code)
        except Exception as ex:
            print('Error refresh token', ex)
            return base_response_error(message="invalid_client", status=status.HTTP_401_UNAUTHORIZED)


class Oauth2ApplicationRegistration(ApplicationRegistration):
    def get_form_class(self):
        return CustomOAuth2ApplicationRegisterForm


class Oauth2ApplicationUpdate(ApplicationUpdate):
    def get_form_class(self):
        return CustomOAuth2ApplicationUpdateForm


class CustomTokenView(TokenView):
    @method_decorator(sensitive_post_parameters("password"))
    def post(self, request, *args, **kwargs):
        try:
            url, headers, body, status = self.create_token_response(request)
            if status == 200:
                body = json.loads(body)
                refresh_token = body.get("refresh_token")
                if refresh_token is not None:
                    token = get_refresh_token_model().objects.get(token=refresh_token)
                    app_authorized.send(sender=self, request=request, token=token)
                    body = {
                        "access_token": token.access_token.token,
                        # "expires_at": str(token.access_token.expires),
                        "expires_at": token.access_token.expires.astimezone(
                            pytz.timezone('Asia/Seoul')).strftime('%Y-%m-%dT%H:%M:%S%z'),
                        "refresh_token": refresh_token,
                        # "refresh_token_expires_at": str(token.expires),
                        "refresh_token_expires_at": token.expires.astimezone(
                            pytz.timezone('Asia/Seoul')).strftime('%Y-%m-%dT%H:%M:%S%z'),
                        "client_id": extract_basic_auth_credentials(request.headers['Authorization']),
                        "mall_id": token.user.mallid,
                        "user_id": token.user.id,
                        "scopes": token.access_token.scope.split(),
                        "issued_at": str(token.access_token.created)
                    }
                    body = json.dumps(body)
            response = HttpResponse(content=body, status=status)

            for k, v in headers.items():
                response[k] = v
            return response
        except Exception as ex:
            print('Error get oauth2 code:', ex)
            return None
