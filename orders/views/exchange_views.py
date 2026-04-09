from django.db import transaction
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer, OpenApiExample
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, mixins

from orders.models.orders_models import OrderProduct
from orders.serializers.exchange_serializers import (
    ExchangeSerializer, BulkOrderExchangeSerializer, OrderExchangeSerializer, OrderExchangeUpdateSerializer
)
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Exchange'])
class ExchangeViewSet(mixins.RetrieveModelMixin, GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = ExchangeSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
        "DELETE": [["write_order"]],
    }

    def get_serializer_class(self):
        if self.action == 'create':
            return BulkOrderExchangeSerializer
        return super().get_serializer_class()

    lookup_field = 'claim_code'

    @extend_schema(
        methods=['GET'],
        summary="Retrieve an exchange",
        parameters=[
            OpenApiParameter(name='claim_code', type=str, location=OpenApiParameter.PATH)

        ],
        responses={200: inline_serializer(
            name='ExchangeResponseSerializer', fields={'exchange': ExchangeSerializer()})},
        description="""Enter the exchange number to inquire about the order in which the exchange has been received.
You can check the order number, return number, reason, and scheduled exchange date."""
    )
    def retrieve(self, request, claim_code):
        fields = request.query_params.get('fields')
        if fields:
            fields = fields.split(',')
        else:
            fields = None

        context = {'claim_code': claim_code}
        serializer = ExchangeSerializer(data=request.data, context=context, fields=fields)
        if serializer.is_valid():
            return Response({'exchange': serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        methods=['POST'],
        request=inline_serializer(
            name='BulkOrderExchangeSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1),
                'requests': OrderExchangeSerializer(many=True)
            }),
        responses={201: inline_serializer(
            name='BulkOrderExchangeResponseSerializer', fields={'exchange': OrderExchangeSerializer(many=True)}
        )},
        examples=[
            OpenApiExample(
                name='Create multiple exchanges',
                value={
                    "shop_no": 1,
                    "requests": [
                        {
                            "order_id": "20190805-0000011",
                            "status": "accepted",
                            "recover_inventory": "T",
                            "add_memo_too": "F",
                            "items": [
                                {
                                    "order_item_code": "20190805-0000011-01",
                                    "quantity": 4,
                                    "exchange_variant_code": None
                                },
                                {
                                    "order_item_code": "20190805-0000011-02",
                                    "quantity": 4,
                                    "exchange_variant_code": "P000000R000C"
                                }
                            ],
                            "same_product": "T"
                        },
                        {
                            "order_id": "20190805-0000012",
                            "status": "accepted",
                            "recover_inventory": "T",
                            "add_memo_too": "F",
                            "items": [
                                {
                                    "order_item_code": "20190805-0000012-01",
                                    "quantity": 4,
                                    "exchange_variant_code": None
                                },
                                {
                                    "order_item_code": "20190805-0000012-02",
                                    "quantity": 4,
                                    "exchange_variant_code": None
                                }
                            ],
                            "same_product": "T"
                        }
                    ]
                },
                request_only=True),
            OpenApiExample(
                name='Create multiple exchanges response',
                value={
                    "exchange": [
                        {
                            "shop_no": 1,
                            "order_id": "20190805-0000011",
                            "status": "accepted",
                            "claim_code": "B20190805-0000007",
                            "items": [
                                {
                                    "order_item_code": "20190805-0000011-01",
                                    "quantity": 4,
                                    "exchange_variant_code": None
                                },
                                {
                                    "order_item_code": "20190805-0000011-02",
                                    "quantity": 4,
                                    "exchange_variant_code": "P000000R000C"
                                }
                            ],
                            "exchanged_items": [
                                # {
                                #     "order_item_code": "20190805-0000011-03"
                                # },
                                # {
                                #     "order_item_code": "20190805-0000011-04"
                                # }
                            ]
                        },
                        {
                            "shop_no": 1,
                            "order_id": "20190805-0000012",
                            "status": "accepted",
                            "claim_code": "B20190805-0000008",
                            "items": [
                                {
                                    "order_item_code": "20190805-0000012-01",
                                    "quantity": 4,
                                    "exchange_variant_code": None
                                },
                                {
                                    "order_item_code": "20190805-0000012-02",
                                    "quantity": 4,
                                    "exchange_variant_code": None
                                }
                            ],
                            "exchanged_items": [
                                # {
                                #     "order_item_code": "20190805-0000012-03"
                                # },
                                # {
                                #     "order_item_code": "20190805-0000012-04"
                                # }
                            ]
                        }
                    ]
                },
                response_only=True),
        ],
        summary="Create multiple exchanges",
        description="""Register a status as either accepted or complete for an exchange request."""
    )
    def create(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid requests format", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        exchange_serializers = OrderExchangeSerializer(data=request_data, many=True)
        if not exchange_serializers.is_valid():
            for idx, errors in enumerate(exchange_serializers.errors):
                if errors:
                    return base_response_error(
                        message=list(errors.values())[0][0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            with transaction.atomic():
                exchange_response = exchange_serializers.save()
        except Exception as ex:
            print("Error when creating multiples exchanges:", ex)
            return base_response_error(
                message="An error occur when creating multiple exchanges", status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({'exchange': exchange_response}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        request=inline_serializer(
            name='BulkOrderExchangeUpdateSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'requests': OrderExchangeUpdateSerializer(many=True)
            }
        ),
        responses={200: inline_serializer(
            name='BulkOrderExchangeUpdateResponseSerializer',
            fields={'exchange': OrderExchangeUpdateSerializer(many=True)}
        )},
        summary="Update multiple order exchanges",
        parameters=[

        ],
        description="""Edit a specific order for which an exchange has been requested.
        
Withdraw multiple exchange requests, enter reasons for withdrawal and restore inventories. \n
Should a collection request submitted be no longer valid, you must contact the courier directly to cancel the 
request.""")
    def update(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        exchange_serializers = OrderExchangeUpdateSerializer(data=request_data, many=True)
        if not exchange_serializers.is_valid():
            for idx, errors in enumerate(exchange_serializers.errors):
                if errors:
                    return base_response_error(
                        message=list(errors.values())[0][0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            with transaction.atomic():
                exchange_response = exchange_serializers.save()
        except Exception as ex:
            print("Error when creating multiples exchanges:", ex)
            return base_response_error(
                message="An error occur when update multiple exchanges",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'exchange': exchange_response}, status=status.HTTP_200_OK)
