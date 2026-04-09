from rest_framework import serializers


class OAuth2ClientRegisterURISerializer(serializers.Serializer):
    oauth_applications_uri = serializers.CharField()


class OAuth2ClientTokenSerializer(serializers.Serializer):
    grant_type = serializers.CharField(
        error_messages={'required': 'unsupported_response_type', 'blank': 'unsupported_response_type',
                        'null': 'unsupported_response_type'})
    code = serializers.CharField(
        error_messages={'required': 'invalid_grant', 'blank': 'invalid_grant', 'null': 'invalid_grant'},
        help_text='Enter the issued code.')

    @staticmethod
    def validate_grant_type(grant_type):
        if grant_type != 'authorization_code':
            raise serializers.ValidationError('unsupported_response_type')

        return grant_type


class OAuth2ClientTokenRefreshSerializer(serializers.Serializer):
    grant_type = serializers.CharField(
        error_messages={'required': 'unsupported_grant_type', 'blank': 'unsupported_grant_type',
                        'null': 'unsupported_grant_type'})
    refresh_token = serializers.CharField(
        error_messages={'required': 'invalid_request', 'blank': 'invalid_request',
                        'null': 'invalid_request'})

    @staticmethod
    def validate_grant_type(grant_type):
        if grant_type != 'refresh_token':
            raise serializers.ValidationError('unsupported_grant_type')

        return grant_type


class Oauth2AuthorizeSerializer(serializers.Serializer):
    client_id = serializers.CharField(help_text='Your client ID')
    response_type = serializers.CharField(default='code')
    # redirect_uri = serializers.CharField(required=False, help_text='Redirect after success authorization')
    # scope = serializers.CharField(help_text='Oauth scopes')
    # state = serializers.CharField(required=False)
