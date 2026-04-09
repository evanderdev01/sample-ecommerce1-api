from rest_framework import serializers
from django.contrib.auth import get_user_model

from utils.base_serializer import BaseSerializer, BaseModelSerializer

User = get_user_model()


class UserRegistrationSerializer(BaseModelSerializer):
    class Meta:
        model = User
        fields = ('email', 'mallid', 'password')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        email = validated_data.get('email')
        mallid = validated_data.get('mallid')
        if not User.objects.filter(email=email, mallid=mallid).exists():
            user = User.objects.create_user(**validated_data)
            return user
        raise serializers.ValidationError(f'User with email: "{email}", mallid: "{mallid}" already existsl')


class PasswordUpdateSerializer(BaseSerializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)
