from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer, OpenApiExample
from orders.models.orders_models import OrderProduct
from orders.serializers.exchange_serializers import OrderExchangeReversalSerializer
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Orders exchangerequests'])
class OrderExchangeRequestViewSet(GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = OrderExchangeReversalSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "PUT": [["write_order"]],
    }

    @extend_schema(
        methods=['PUT'],
        summary="Reject an exchange request",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
            OpenApiParameter(name='claim_code', type=str, location=OpenApiParameter.PATH, required=True),
        ],
        request=inline_serializer(
            name='OrderExchangeReversalRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text='Shop number'),
                'request': OrderExchangeReversalSerializer(),
            }),
        responses={200: inline_serializer(
            name='OrderExchangeReversalResponseSerializer',
            fields={'exchange': OrderExchangeReversalSerializer()}
        )},
        examples=[
            OpenApiExample(
                name='Reject an exchange request',
                value={
                    "shop_no": 1,
                    "request": {
                        "order_item_code": [
                            "20200723-0000001-01",
                            "20200723-0000001-02"
                        ],
                        "undone": "T",
                        "reason_type": "I",
                        "reason": "Sold Out",
                        "display_reject_reason": "F",
                        "reject_reason": None
                    }
                },
                request_only=True
            ),
            OpenApiExample(
                name='Reject an exchange request response',
                value={
                    "exchangerequests": {
                        "shop_no": 1,
                        "order_id": "20200723-0000001",
                        "order_item_code": [
                            "20200723-0000001-01",
                            "20200723-0000001-02"
                        ],
                        "undone": "T",
                        "additional_payment_gateway_cancel": {
                            "success": [
                                "20200723-0000001-01",
                                "20200723-0000001-02"
                            ],
                            "fail": None
                        }
                    }
                }
                ,
                response_only=True
            )
        ],
        description="""Deny to accept an exchange request.

Reason & exchange request number are required."""
    )
    def update(self, request, order_id):
        request_data = request.data.get('request')
        if not request_data or not isinstance(request_data, dict):
            return base_response_error(
                message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        request_data['order_id'] = order_id
        serializer = OrderExchangeReversalSerializer(data=request_data)
        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        serializer.save()
        return Response({'exchangerequests': serializer.data})
