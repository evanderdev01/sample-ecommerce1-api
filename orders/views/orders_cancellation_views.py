from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer, OpenApiExample
from orders.models.orders_models import OrderProduct
from orders.serializers.cancellation_serializers import OrderCancellationSerializer, OrderCancellationReversalSerializer
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Orders cancellation'])
class OrderCancellationViewSet(GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = OrderCancellationSerializer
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
        summary="Create an order cancellation information",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
        ],
        request=inline_serializer(
            name='OrderCancellationCreateRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'request': OrderCancellationSerializer(),
            }),
        examples=[
            OpenApiExample(name='Create an order cancellation response',
                           response_only=True,
                           value={
                               "cancellation": {
                                   "shop_no": 1,
                                   "order_id": "20190805-0000011",
                                   "status": "canceled",
                                   "claim_code": "C20190805-0000007",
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
                           })],
        description="""You can cancel certain pre-delivery orders.

If you cancel using the API, you can proceed with PG cancellation along with the refund completion process. \n
In case of partial cancellation, each refund amount will be automatically calculated and refunded."""
    )
    def create(self, request, order_id):
        request_data = request.data.get('request')
        if not request_data or not isinstance(request_data, dict):
            return base_response_error(message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        request_data['order_id'] = order_id
        serializer = OrderCancellationSerializer(data=request_data)

        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        cancellation_response = serializer.save()
        return Response({'cancellation': cancellation_response})

    @extend_schema(
        methods=['PUT'],
        summary="Update order cancellation",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
            OpenApiParameter(name='claim_code', type=str, location=OpenApiParameter.PATH, required=True),
        ],
        request=inline_serializer(
            name='OrderCancellationUpdateRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'request': OrderCancellationReversalSerializer(),
            }
        ),
        examples=[
            OpenApiExample(name='Create cancellation details response',
                           response_only=True,
                           value={
                               "cancellation": {
                                   "shop_no": 1,
                                   "order_id": "20190805-0000011",
                                   "claim_code": "C20190805-0000007",
                                   "recover_inventory": "T",
                                   "items": [
                                       {
                                           "order_item_code": "20190805-0000011-01"
                                       },
                                       {
                                           "order_item_code": "20190805-0000011-02"
                                       }
                                   ],
                                   "undone": "T",
                                   "add_memo_too": "F",
                                   "undone_reason_type": "A",
                                   "undone_reason": "Change of mind",
                                   "expose_order_detail": "T",
                                   "exposed_undone_reason": "Dear customer, It has been undone as discussed. Thank you."
                               }
                           })],
        description="""You can cancel your order. \n
You can modify the order status of an order that has been canceled to the status before the cancellation. \n
Cancellation of the order can be withdrawn by withdrawing the cancellation of the order, and the reason for the \n
withdrawal can be restored or entered."""
    )
    def update(self, request, order_id, claim_code):
        request_data = request.data.get('request')
        if not request_data or not isinstance(request_data, dict):
            return base_response_error(
                message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        request_data.update({'order_id': order_id, 'claim_code': claim_code})
        serializer = OrderCancellationReversalSerializer(instance=None, data=request_data)
        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        cancellation_response = serializer.save()
        return Response({'cancellation': cancellation_response})
