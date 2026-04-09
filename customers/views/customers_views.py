from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework.response import Response
from rest_framework import status, mixins
from rest_framework.viewsets import GenericViewSet

from customers.models import Member
from customers.pagination import CustomerPaginator
from customers.serializers.customers_serializers import CustomerSerializer, CustomerQueryParamsSerializer, \
    CustomerDeleteSerializer
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Customers'])
class CustomerViewSet(mixins.DestroyModelMixin, GenericViewSet):
    queryset = Member.objects.all()
    serializer_class = CustomerSerializer
    pagination_class = CustomerPaginator
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    lookup_field = 'member_id'
    required_alternate_scopes = {
        "GET": [["read_customer"]],
        "POST": [["write_customer"]],
        "PUT": [["write_customer"]],
        "DELETE": [["write_customer"]],
    }

    @extend_schema(
        methods=['GET'],
        summary="Retrieve a list of customers",
        parameters=[
            # OpenApiParameter(
            #     name='shop_no', type=int, location=OpenApiParameter.QUERY, required=False,
            #     description='Shop Number'),
            OpenApiParameter(
                name='cellphone', type=str, location=OpenApiParameter.QUERY, required=False,
                description="""Mobile

You can search multiple item with ,(comma)""",
                examples=[
                    OpenApiExample(
                        name='Retrieve a list of customers',
                        value='',
                        request_only=True
                    ),
                    OpenApiExample(
                        name='Retrieve customer using cell phone number',
                        value='01030951540,01000000000',
                        request_only=True
                    ),
                ]),
            OpenApiParameter(
                name='member_id', type=str, location=OpenApiParameter.QUERY, required=False,
                examples=[
                    OpenApiExample(
                        name='Retrieve a list of customers',
                        value='',
                        request_only=True
                    ),
                    OpenApiExample(
                        name='Retrieve customer using member id',
                        value='tiffany,zardsama',
                        request_only=True
                    ),
                ],
                description="""Member id

You can search multiple item with ,(comma)""")
        ],
        responses={200: CustomerSerializer(many=True)},
        description="""Search for specific members who have joined the shopping mall.

The member's mobile phone or member ID must be specified as the search criteria.""")
    def list(self, request):
        request_serializer = CustomerQueryParamsSerializer(data=request.query_params)
        request_serializer.is_valid(raise_exception=True)

        # shop_no = request_serializer.validated_data.get('shop_no', None)
        cellphones = request_serializer.validated_data.get('cellphone', None)
        member_ids = request_serializer.validated_data.get('member_id', None)

        filters = Q()

        if cellphones:
            filters &= Q(cell__in=cellphones)

        if member_ids:
            filters &= Q(member_id__in=member_ids)

        customers = self.get_queryset().filter(filters)

        serializer = self.get_serializer(customers, many=True)
        return Response(data={'customers': serializer.data})

    @extend_schema(
        methods=['DELETE'],
        summary="Delete an account",
        responses={200: inline_serializer(
            name='CustomerDeleteResponseSerializer', fields={'customer': CustomerDeleteSerializer()})},
        description="""Delete an account""")
    def destroy(self, request, member_id):
        try:
            self.get_queryset().get(member_id=member_id).delete()

            return Response({'customer': {'shop_no': 1, 'member_id': member_id},
                             'status': status.HTTP_200_OK})
        except ObjectDoesNotExist:
            return base_response_error(message='Account not found', status=status.HTTP_404_NOT_FOUND)

        except Exception as ex:
            print('Error delete an account:', ex)
            return base_response_error(
                message='an error occur when trying to delete an account', status=status.HTTP_500_INTERNAL_SERVER_ERROR)
