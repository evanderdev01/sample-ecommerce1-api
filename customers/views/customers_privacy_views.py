import datetime
from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework.response import Response
from rest_framework import status, serializers
from rest_framework.viewsets import ReadOnlyModelViewSet

from customers.models import Member, BizMember
from customers.pagination import CustomerPrivacyPaginator
from customers.serializers.customers_privacy_serializers import (
    CustomerPrivacySerializer, CustomerPrivacyQueryParamsSerializer, CustomerPrivacyDetailQueryParamsSerializer,
    CustomerPrivacyUpdateSerializer
)
from customers.utils.utils import customers_privacy_field_mapping
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Customersprivacy'])
class CustomerPrivacyViewSet(ReadOnlyModelViewSet):
    queryset = Member.objects.all()
    serializer_class = CustomerPrivacySerializer
    pagination_class = CustomerPrivacyPaginator
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    lookup_field = 'member_id'
    required_alternate_scopes = {
        "GET": [["read_customer"]],
        "POST": [["write_customer"]],
        "PUT": [["write_customer"]],
        "DELETE": [["write_customer"]],
    }

    def get_serializer_class(self):
        if self.action == 'update':
            return CustomerPrivacyUpdateSerializer
        return super().get_serializer_class()

    @extend_schema(
        methods=['GET'],
        summary="Retrieve a list of customer information",
        parameters=[
            # OpenApiParameter(
            #     name='shop_no', type=int, location=OpenApiParameter.QUERY, required=False,
            #     description='Shop Number'),

            OpenApiParameter(
                name='start_date', type=datetime.date, location=OpenApiParameter.QUERY, required=True,
                description="Search Start Date"),
            OpenApiParameter(
                name='end_date', type=datetime.date, location=OpenApiParameter.QUERY, required=False,
                description="Search End Date"),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve boards with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve customer information using fields parameter',
                                                value='name,phone,cellphone,email,sms,news_mail,birthday'),
                                 OpenApiExample(name='Example 2: Retrieve a list of customer information',
                                                value='')]),
            OpenApiParameter(name='limit', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Set the maximum number of search result.'),
            OpenApiParameter(name='offset', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Start location of list.'),
            OpenApiParameter(
                name='member_id', type=str, location=OpenApiParameter.QUERY, required=False,
                examples=[
                    OpenApiExample(
                        name='Retrieve a list of customer information',
                        value='',
                        request_only=True
                    ),
                    OpenApiExample(
                        name='Retrieve a specific customer information using member_id',
                        value='zardsama',
                        request_only=True
                    ),
                ],
                description="Retrieve a specific customer information using member_id")
        ],

        responses={200: CustomerPrivacySerializer(many=True)},
        description="""Check the list of members who joined the shopping mall. \n
You can check the member ID, name, mobile phone, etc.""")
    def list(self, request):
        request_serializer = CustomerPrivacyQueryParamsSerializer(data=request.query_params)
        request_serializer.is_valid(raise_exception=True)

        # shop_no = request_serializer.validated_data.get('shop_no', None)
        member_id = request_serializer.validated_data.get('member_id', None)
        start_date = request_serializer.validated_data.get('start_date', None)
        end_date = request_serializer.validated_data.get('end_date', None)
        fields = request_serializer.validated_data.get('fields', None)

        filters = Q()
        date_filters = Q()

        if start_date is not None and end_date is not None:
            if start_date > end_date:
                return base_response_error(
                    message='[start_date] cannot be greater than [end_date]. (parameter.start_date)',
                    status=status.HTTP_422_UNPROCESSABLE_ENTITY
                )

            date_filters &= Q(reg_date__range=(start_date, end_date))

        if member_id:
            filters = Q(member_id=member_id)
        if fields:
            model_fields = list(set(val for field in fields if field in customers_privacy_field_mapping
                                    for val in customers_privacy_field_mapping[field]))
            customers = self.get_queryset().only(*model_fields).filter(filters & date_filters)
        else:
            customers = self.get_queryset().filter(filters & date_filters)

        paginator = self.pagination_class()

        customers = paginator.paginate_queryset(customers, request)

        refs = [customer.no for customer in customers]

        biz_customer_refs = BizMember.objects.filter(ref__in=refs).values_list('ref', flat=True)

        serializer = self.get_serializer(
            customers, many=True, fields=fields, context={'biz_customer_refs': biz_customer_refs})
        return Response(data={'customers': serializer.data})

    @extend_schema(
        methods=['GET'],
        summary="Retrieve a customer information",
        responses={200: inline_serializer(
            name='CustomerPrivacyResponseSerializer', fields={'customer': CustomerPrivacySerializer()})},
        parameters=[
            # OpenApiParameter(
            #     name='shop_no', type=int, location=OpenApiParameter.QUERY, required=False,
            #     description='Shop Number'),
            OpenApiParameter(
                name='member_id', type=str, location=OpenApiParameter.PATH, description='Member ID'),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve boards with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve customer information using fields parameter',
                                                value='name,phone,cellphone,email,sms,news_mail,birthday'),
                                 OpenApiExample(name='Example 2: Retrieve a list of customer information',
                                                value='')]),],
        description="""Check the member using the member ID.
You can check your name, English name, mobile phone number, e-mail, etc.""")
    def retrieve(self, request, member_id):
        request_serializer = CustomerPrivacyDetailQueryParamsSerializer(data=request.query_params)
        request_serializer.is_valid(raise_exception=True)
        fields = request_serializer.validated_data.get('fields', None)
        try:
            if fields:
                model_fields = list(set(val for field in fields if field in customers_privacy_field_mapping
                                        for val in customers_privacy_field_mapping[field]))
                customer = self.get_queryset().only(*model_fields).get(member_id=member_id)
            else:
                customer = self.get_queryset().get(member_id=member_id)
        except Exception as ex:
            print('Error while retrieving customer privacy:', ex)
            return base_response_error(message='[member_id] does not exists (parameter.member_id)',
                                       status=status.HTTP_404_NOT_FOUND)

        biz_customer_refs = BizMember.objects.filter(ref=customer.no).values_list('ref', flat=True)

        serializer = self.get_serializer(
            customer, context={'biz_customer_refs': biz_customer_refs}, fields=fields)

        return Response(data={'customer': serializer.data})

    @extend_schema(
        methods=['GET'],
        summary="Retrieve a count of customer information",
        description="Check the number of members who have joined the shopping mall.",
        responses={200: inline_serializer(
            name='CustomerPrivacyCount', fields={'count': serializers.IntegerField(default=3)})},)
    def count(self, request):
        count_customers = self.get_queryset().count()
        return Response(data={'count': count_customers})

    @extend_schema(
        methods=['PUT'],
        summary="Update a customer information",
        request=inline_serializer(name='CustomerPrivacyUpdate', fields={
            'shop_no': serializers.IntegerField(default=1, required=False),
            'request': CustomerPrivacySerializer()
        }),
        responses={200: inline_serializer(
            name='CustomerPrivacyUpdateResponseSerializer', fields={'customer': CustomerPrivacySerializer()})},
        description="""Modify the member information using the member ID. \n
Change SMS reception status, birthday, address, etc.""")
    def update(self, request, member_id):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            customer = self.get_queryset().get(member_id=member_id)
        except Exception as ex:
            print('Error while retrieving customer privacy:', ex)
            return base_response_error(
                message='[member_id] does not exists (parameter.member_id)', status=status.HTTP_404_NOT_FOUND)

        biz_customer_refs = BizMember.objects.filter(ref=customer.no).values_list('ref', flat=True)

        serializer = self.get_serializer(customer, data=data, partial=True,
                                         context={'biz_customer_refs': biz_customer_refs})
        if not serializer.is_valid():
            errors = list(serializer.errors.values())[0]
            if isinstance(errors, dict):
                errors = errors[list(errors.keys())[0]]
            if isinstance(errors, list):
                if isinstance(errors[0], dict):
                    for error in errors:
                        if error:
                            return base_response_error(
                                message=error[list(error.keys())[0]][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        instance = serializer.save()

        response_serializer = CustomerPrivacySerializer(
            instance, context={'biz_customer_refs': biz_customer_refs})

        return Response(data={'customer': response_serializer.data})

