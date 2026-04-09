import datetime

import pytz
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers


class BaseSerializer(serializers.Serializer):
    def get_fields(self):
        fields = super().get_fields()
        for field_name, field in fields.items():
            field.error_messages['required'] = f'[{field_name}] is a required field. (parameter.{field_name})'
            field.error_messages['blank'] = f'[{field_name}] cannot be blank. (parameter.{field_name})'
            field.error_messages['null'] = f'[{field_name}] cannot be null. (parameter.{field_name})'
            field.error_messages['invalid'] = f'[{field_name}] is invalid. (parameter.{field_name})'
            field.error_messages['not_a_list'] = f'[{field_name}] is invalid. (parameter.{field_name})'
        return fields


class BaseModelSerializer(serializers.ModelSerializer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:  # iterate over the serializer fields
            self.fields[field].error_messages['required'] = f'[{field}] is a required field. (parameter.{field})'
            self.fields[field].error_messages['blank'] = f'[{field}] cannot be blank. (parameter.{field})'
            self.fields[field].error_messages['null'] = f'[{field}] cannot be null. (parameter.{field})'
            self.fields[field].error_messages['invalid'] = f'[{field}] is invalid. (parameter.{field})'
            self.fields[field].error_messages['not_a_list'] = f'[{field}] is invalid. (parameter.{field})'

    def create(self, validated_data):
        pass

    def update(self, instance, validated_data):
        pass


@extend_schema_field(OpenApiTypes.DATETIME)
class UnixTimestampField(serializers.Field):
    def to_representation(self, value):
        # return the Seoul time
        if not value:
            return None
        return timezone.datetime.fromtimestamp(value, tz=pytz.timezone('Asia/Seoul')).strftime("%Y-%m-%dT%H:%M:%S%z")

    def to_internal_value(self, data):
        return datetime.datetime.strptime(data, "%Y-%m-%dT%H:%M:%S").timestamp()


@extend_schema_field({'type': 'string', 'example': 'F'})
class CustomBooleanField(serializers.Field):
    def to_representation(self, value):
        return "T" if value == "Y" else "F"

    def to_internal_value(self, data):
        if data not in ("T", "F"):
            raise serializers.ValidationError(
                f"[{self.inpfname}] is invalid (must be 'T' or 'F'). (parameter.{self.inpfname})")
        return "Y" if data == "T" else "N"

    def __init__(self, *args, inpfname=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.inpfname = inpfname
        self.error_messages = {
            'required': f'[{self.inpfname}] is a required field. (parameter.{self.inpfname})',
            'null': f'[{self.inpfname}] cannot be null. (parameter.{self.inpfname})',
            'blank': f'[{self.inpfname}] cannot be blank. (parameter.{self.inpfname})',
            'invalid': f'[{self.inpfname}] is invalid. (parameter.{self.inpfname})'
        }


@extend_schema_field({'type': 'string', 'example': '0.00'})
class CustomFloatField(serializers.Field):
    def __init__(self, *args, **kwargs):
        self.inp_field = kwargs.pop('inp_field', '')
        super().__init__(*args, **kwargs)
        self.error_messages = {
            'required': f'[{self.inp_field}] is a required field. (parameter.{self.inp_field})',
            'null': f'[{self.inp_field}] cannot contain null value. (parameter.{self.inp_field})',
            'blank': f'[{self.inp_field}] cannot contain blank value. (parameter.{self.inp_field})',
            'invalid': f'[{self.inp_field}] cannot contain invalid value. (parameter.{self.inp_field})'
        }

    def to_representation(self, value):
        try:
            return f"{float(value):.2f}"
        except ValueError:
            return "0.00"

    def to_internal_value(self, data):
        try:
            data = float(data)
            if data < 0:
                raise serializers.ValidationError(
                    f"[{self.inp_field}] cannot less than 0. (parameter.{self.inp_field})")

            return data
        except ValueError:
            raise serializers.ValidationError(f"[{self.inp_field}] is invalid. (parameter.{self.inp_field})")


@extend_schema_field({'type': 'string', 'example': '0.00'})
class CustomInvertFloatField(serializers.Field):
    def __init__(self, *args, **kwargs):
        self.inp_field = kwargs.pop('inp_field', '')
        super().__init__(*args, **kwargs)

    def to_representation(self, value):
        try:
            return f"{abs(float(value)):.2f}"
        except ValueError:
            return "0.00"

    def to_internal_value(self, data):
        try:
            return -abs(float(data))
        except ValueError:
            raise serializers.ValidationError(f"[{self.inp_field}] is invalid. (parameter.{self.inp_field})")


class BaseFieldsParamsSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')


class CustomListSerializer(serializers.ListSerializer):
    def __init__(self, *args, **kwargs):
        self.inp_field = kwargs.pop('inp_field', '')
        super().__init__(*args, **kwargs)

    def to_internal_value(self, data):
        if not data:
            raise serializers.ValidationError(f'[{self.inp_field}] cannot be empty. parameter.{self.inp_field}')

        return super(CustomListSerializer, self).to_internal_value(data)


class CustomCharField(serializers.CharField):
    def __init__(self, inp_field=None, **kwargs, ):
        super().__init__(**kwargs)
        self.inp_field = inp_field
        self.error_messages = {
            'required': f'[{self.inp_field}] is a required field. (parameter.{self.inp_field})',
            'null': f'[{self.inp_field}] cannot contain null value. (parameter.{self.inp_field})',
            'blank': f'[{self.inp_field}] cannot contain blank value. (parameter.{self.inp_field})',
            'invalid': f'[{self.inp_field}] cannot contain invalid value. (parameter.{self.inp_field})'
        }
