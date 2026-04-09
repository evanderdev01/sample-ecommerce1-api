from django.db import transaction
from drf_spectacular.utils import extend_schema, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, mixins

from orders.models.orders_models import OrderProduct
from orders.serializers.exchange_serializers import (
    OrderExchangeRequestSerializer, NewOrderExchangeReversalSerializer
)
from sample_ecommerce_api.utils import base_response_error


# # Create your views here.
@extend_schema(tags=['Exchangerequests'])
class ExchangeRequestViewSet(mixins.RetrieveModelMixin, GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = None
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
    }

    lookup_field = 'claim_code'

    @extend_schema(
        methods=['POST'],
        request=inline_serializer(
            name='BulkOrderExchangeRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'requests': OrderExchangeRequestSerializer(many=True)
            }),
        responses={
            201: inline_serializer(
                name="BulkOrderExchangeResponseSerializer",
                fields={"exchangerequests": serializers.ListSerializer(child=serializers.DictField(), default=[
                    {
                        "shop_no": 1,
                        "order_id": "20190228-0000011",
                        "exchange_request_no": 8,
                        "items": [
                            {
                                "order_item_code": "20190228-0000011-01",
                                "quantity": 1
                            },
                            {
                                "order_item_code": "20190228-0000011-02",
                                "quantity": 3
                            }
                        ]
                    },
                    {
                        "shop_no": 1,
                        "order_id": "20190228-0000022",
                        "exchange_request_no": 9,
                        "items": [
                            {
                                "order_item_code": "20190228-0000022-01",
                                "quantity": 2
                            },
                            {
                                "order_item_code": "20190228-0000022-02",
                                "quantity": 2
                            }
                        ]
                    }
                ])})
        },
        summary="Bulk exchange request API",
        description="""You can process exchange requests for specific orders. \n
You can request multiple exchanges at the same time with ,(comma). \n
You can register the reason for the exchange and whether or not to apply for collection."""
    )
    def create(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid requests format", status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        exchange_serializers = OrderExchangeRequestSerializer(data=request_data, many=True)
        if not exchange_serializers.is_valid():
            for idx, errors in enumerate(exchange_serializers.errors):
                if errors:
                    return base_response_error(
                        message=list(errors.values())[0][0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            with transaction.atomic():
                exchange_requests_response = exchange_serializers.save()
        except Exception as ex:
            print("Error when saving exchange requests: ", ex)
            return base_response_error(
                message="An error occur when creating exchange requests.", status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({'exchangerequests': exchange_requests_response}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        request=inline_serializer(
            name='NewBulkOrderExchangeRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'requests': NewOrderExchangeReversalSerializer(many=True)
            }),
        summary="Reject an exchange request for multiple items",
        responses={
            200: inline_serializer(
                name="NewBulkOrderExchangeResponseSerializer",
                fields={"exchangerequests": serializers.ListSerializer(child=serializers.DictField(), default=[
                    {
                        "shop_no": 1,
                        "order_id": "20190228-0000011",
                        "undone": "T",
                        "order_item_code": [
                            "20190228-0000011-01",
                            "20190228-0000011-02"
                        ],
                        "additional_payment_gateway_cancel": {
                            "success": [
                                "20190228-0000011-01",
                                "20190228-0000011-02"
                            ],
                            "fail": None
                        }
                    },
                    {
                        "shop_no": 1,
                        "order_id": "20190228-0000022",
                        "undone": "T",
                        "order_item_code": [
                            "20190228-0000022-01",
                            "20190228-0000022-02"
                        ],
                        "additional_payment_gateway_cancel": {
                            "success": [
                                "20190228-0000022-01",
                                "20190228-0000022-02"
                            ],
                            "fail": None
                        }
                    }
                ])})
        },
        parameters=[

        ],
        description="""You can change the status of a requesting exchange for a specific stock of the order for which 
an exchange has been requested. \n
You can reject the application and enter the reason. \n
, (comma) allows you to change the status of several exchange requests at the same time.""")
    def update(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid requests format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        exchange_serializers = NewOrderExchangeReversalSerializer(data=request_data, many=True)
        if not exchange_serializers.is_valid():
            for idx, errors in enumerate(exchange_serializers.errors):
                if errors:
                    return base_response_error(
                        message=list(errors.values())[0][0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            with transaction.atomic():
                exchange_requests_response = exchange_serializers.save()
        except Exception as ex:
            print("Error when updating exchange requests: ", ex)
            return base_response_error(
                message="An error occur when updating exchange requests.", status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'exchangerequests': exchange_requests_response}, status=status.HTTP_200_OK)
