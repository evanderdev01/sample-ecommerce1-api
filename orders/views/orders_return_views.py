from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer, OpenApiExample
from orders.models.orders_models import OrderProduct
from orders.serializers.return_serializers import OrderReturnSerializer, OrderReturnUpdateSerializer
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Orders return'])
class OrderReturnViewSet(GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = OrderReturnSerializer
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
        summary="Create an order return information",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
        ],
        request=inline_serializer(
            name='OrderReturnCreateRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'request': OrderReturnSerializer()}),
        examples=[
            OpenApiExample(
                name='Create an order return information response',
                value={
                    "return": {
                        "shop_no": 1,
                        "order_id": "20190805-0000011",
                        "status": "returned",
                        "claim_code": "C20190805-0000007",
                        "pickup_completed": "T",
                        "items": [
                            {
                                "order_item_code": "20190805-0000011-01",
                                "quantity": 4
                            },
                            {
                                "order_item_code": "20190805-0000011-02",
                                "quantity": 4
                            }
                        ]
                    }
                },
                response_only=True,
            ),
        ],
        description="""The ability to return one order after a particular shipment. \n
If the return is completed using the API, PG cancellation can be carried out along with the refund completion process. 
(payment_gateway_cancel: If requested by "T") \n
For partial returns, each refund amount will be automatically calculated and refunded."""
    )
    def create(self, request, order_id):
        request_data = request.data.get('request')
        if not request_data or not isinstance(request_data, dict):
            return base_response_error(message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        request_data.update({'order_id': order_id})
        serializer = OrderReturnSerializer(data=request_data)
        if not serializer.is_valid():
            errors = list(serializer.errors.values())[0]
            if isinstance(errors, dict):
                errors = errors[list(errors.keys())[0]]
            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        order_return_response = serializer.save()
        return Response({'return': order_return_response}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        summary="Update order return",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
            OpenApiParameter(name='claim_code', type=str, location=OpenApiParameter.PATH, required=True),
        ],
        request=inline_serializer(
            name='OrderReturnUpdateRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'request': OrderReturnUpdateSerializer()}),
        examples=[
            OpenApiExample(
                name='Update an order return response',
                value={
                    "return": {
                        "shop_no": 1,
                        "order_id": "20190228-0000011",
                        "claim_code": "C20190228-0000004",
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
                        "refund_method_code": [
                            "F",
                            "T"
                        ],
                        "refund_bank_code": "bank_82",
                        "refund_bank_account_no": "000000111111",
                        "refund_bank_account_holder": "John Doe",
                        "combined_refund_method": None,
                        "recover_inventory": "T",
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
                },
                response_only=True),
        ],
        description="""This is a feature to modify a receipt status for an order's specific return number. \n
You can edit an order for which a return has been requested. \n
You can withdraw a return request, enter a reason for withdrawal and restore inventory. \n
Should a collection request submitted be no longer valid, you must contact the courier directly to cancel the request.
"""
    )
    def update(self, request, order_id, claim_code):
        request_data = request.data.get('request')
        if not request_data or not isinstance(request_data, dict):
            return base_response_error(message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        request_data.update({'order_id': order_id, 'claim_code': claim_code})
        serializer = OrderReturnUpdateSerializer(data=request_data)
        if not serializer.is_valid():
            errors = list(serializer.errors.values())[0]
            if isinstance(errors, dict):
                errors = errors[list(errors.keys())[0]]
            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        order_return_response = serializer.save()
        return Response({'return': order_return_response}, status=status.HTTP_200_OK)
