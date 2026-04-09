from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from orders.models.orders_models import OrderProduct
from orders.serializers.exchange_serializers import OrderExchangeSerializer, OrderExchangeUpdateSerializer
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Orders exchange'])
class OrderExchangeViewSet(GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = OrderExchangeSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
        "DELETE": [["write_order"]],
    }

    @extend_schema(
        methods=['POST'],
        summary="Create an order exchange",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
        ],
        request=OrderExchangeSerializer,
        responses={201: OrderExchangeSerializer},
        examples=[
            OpenApiExample(
                name='Create an order exchange',
                value={
                    "shop_no": 1,
                    "request": {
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
                    }
                }, request_only=True),
            OpenApiExample(
                name='Create an order exchange response',
                value={
                    "exchange": {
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
                            {
                                "order_item_code": "20190805-0000011-03"
                            },
                            {
                                "order_item_code": "20190805-0000011-04"
                            }
                        ]
                    }
                }, response_only=True),
        ],
        description="""Order exchange is a function related to the status of the order's exchange receipt.
You can accept exchanges for specific orders and modify the status of orders that have been accepted for exchanges."""
    )
    def create(self, request, order_id):
        request_data = request.data.get('request')
        if not request_data or not isinstance(request_data, dict):
            return base_response_error(message="Invalid request format.", status=status.HTTP_400_BAD_REQUEST)

        request_data['order_id'] = order_id
        serializer = OrderExchangeSerializer(data=request_data)
        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        serializer.save()
        return Response({'exchange': serializer.data}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        summary="Update an order exchange",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
            OpenApiParameter(name='claim_code', type=str, location=OpenApiParameter.PATH, required=True),
        ],
        request=OrderExchangeUpdateSerializer,
        responses={200: OrderExchangeUpdateSerializer},
        examples=[
            OpenApiExample(
                name='Update an order exchange',
                value={
                    "shop_no": 1,
                    "request": {
                        "status": "processing",
                        "pickup_completed": "T",
                        "carrier_id": None,
                        "return_invoice_no": None,
                        "return_shipping_company_name": None,
                        "return_invoice_success": None,
                        "return_invoice_fail_reason": None,
                        "items": [
                            {
                                "order_item_code": "20190228-0000011-01"
                            },
                            {
                                "order_item_code": "20190228-0000011-02"
                            }
                        ],
                        "recover_inventory": "T",
                        "exchanged_after_collected": None,
                        "request_pickup": None,
                        "pickup": None,
                        "undone": None,
                        "add_memo_too": None,
                        "undone_reason_type": None,
                        "undone_reason": None,
                        "expose_order_detail": None,
                        "exposed_undone_reason": None
                    }
                }, request_only=True),
            OpenApiExample(
                name='Update an order exchange response',
                value={
                    "exchange": {
                        "shop_no": 1,
                        "order_id": "20190228-0000011",
                        "claim_code": "B20190228-0000004",
                        "status": "processing",
                        "pickup_completed": "T",
                        "carrier_id": None,
                        "return_invoice_no": None,
                        "return_shipping_company_name": None,
                        "return_invoice_success": None,
                        "return_invoice_fail_reason": None,
                        "recover_inventory": "T",
                        "exchanged_after_collected": None,
                        "items": [
                            {
                                "order_item_code": "20190228-0000011-01"
                            },
                            {
                                "order_item_code": "20190228-0000011-02"
                            }
                        ],
                        "request_pickup": None,
                        "pickup": {
                            "name": None,
                            "phone": None,
                            "cellphone": None,
                            "zipcode": None,
                            "address1": None,
                            "address2": None
                        },
                        "undone": None,
                        "add_memo_too": None,
                        "undone_reason_type": None,
                        "undone_reason": None,
                        "expose_order_detail": None,
                        "exposed_undone_reason": None
                    }
                }, response_only=True),
        ],
        description="""You can edit a specific order for which an exchange has been requested.

You can withdraw an exchange request, enter a reason for withdrawal and restore inventory. \n
Should a collection request submitted be no longer valid, you must contact the courier directly to cancel the request."""
    )
    def update(self, request, order_id, claim_code):
        request_data = request.data.get('request')
        if not request_data or not isinstance(request_data, dict):
            return base_response_error(message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        request_data.update({'order_id': order_id, 'claim_code': claim_code})
        serializer = OrderExchangeUpdateSerializer(data=request_data)
        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        serializer.save()
        return Response({'exchange': serializer.data}, status=status.HTTP_200_OK)
