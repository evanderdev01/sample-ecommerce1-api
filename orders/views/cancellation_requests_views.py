from django.db import transaction
from drf_spectacular.utils import extend_schema, inline_serializer, OpenApiExample
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, mixins
from orders.models.orders_models import OrderProduct
from orders.serializers.cancellation_requests_serializers import OrderCancellationRequestSerializer
from orders.serializers.orders_cancellation_serializers import NewOrderCancellationReversalSerializer
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Cancellationrequests'])
class CancellationRequestViewSet(mixins.RetrieveModelMixin, GenericViewSet):
    queryset = OrderProduct.objects.all()
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
    }

    lookup_field = 'claim_code'

    @extend_schema(
        methods=['POST'],
        request=inline_serializer(name='BulkOrderCancellationRequestSerializer',
                                  fields={
                                      "shop_no": serializers.IntegerField(
                                          required=False, default=1, help_text="Shop number"),
                                      "requests": OrderCancellationRequestSerializer(many=True)
                                  }),
        responses={201: inline_serializer(
            name='OrderCancellationRequestsResponseSerializer',
            fields={'cancellationrequests': OrderCancellationRequestSerializer(many=True)})},
        examples=[
            OpenApiExample(
                name='Create a cancellation request for multiple items',
                value={
                    "shop_no": 1,
                    "requests": [
                        {
                            "order_id": "20190228-0000011",
                            "reason_type": "A",
                            "reason": "Change of mind",
                            "refund_bank_code": "bank_82",
                            "refund_bank_account_no": "000000111111",
                            "refund_bank_account_holder": "John Doe",
                            "items": [
                                {
                                    "order_item_code": "20190228-0000011-01",
                                    "quantity": 2
                                },
                                {
                                    "order_item_code": "20190228-0000011-02",
                                    "quantity": 3
                                }
                            ]
                        },
                        {
                            "order_id": "20190228-0000022",
                            "reason_type": "A",
                            "reason": "Change of mind",
                            "refund_bank_code": "bank_82",
                            "refund_bank_account_no": "000000111111",
                            "refund_bank_account_holder": "John Doe",
                            "items": [
                                {
                                    "order_item_code": "20190228-0000022-01",
                                    "quantity": 1
                                },
                                {
                                    "order_item_code": "20190228-0000022-02",
                                    "quantity": 2
                                }
                            ]
                        }
                    ]
                },
                request_only=True,
            ),
            OpenApiExample(
                name='Create a cancellation request for multiple items response',
                value={
                    "cancellationrequests": [
                        {
                            "shop_no": 1,
                            "order_id": "20190228-0000011",
                            "items": [
                                {
                                    "order_item_code": "20190228-0000011-01",
                                    "quantity": 2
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
                            "items": [
                                {
                                    "order_item_code": "20190228-0000022-01",
                                    "quantity": 1
                                },
                                {
                                    "order_item_code": "20190228-0000022-02",
                                    "quantity": 2
                                }
                            ]
                        }
                    ]
                },
                response_only=True
            )
        ],
        summary="Create a cancellation request for multiple items",
        description="""You can request cancellation.

You can enter the account number to be refunded if it is the reason for cancellation and account refund. \n
You can request cancellation of several cases at the same time with ,(comma)."""
    )
    def create(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(
                message="Invalid requests format", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if not isinstance(request_data, list) or not request_data:
            return base_response_error(
                message="Requests expect to be a list of items. (parameter.requests)",
                status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        cancellation_serializers = OrderCancellationRequestSerializer(data=request_data, many=True)
        if not cancellation_serializers.is_valid():
            for idx, errors in enumerate(cancellation_serializers.errors):
                if errors:
                    return base_response_error(
                        message=list(errors.values())[0][0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            with transaction.atomic():
                cancellation_requests_response = cancellation_serializers.save()
        except Exception as ex:
            print("Error creating cancellation requests:", ex)
            return base_response_error(
                message="An error occur when creating cancellation requests.",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'cancellationrequests': cancellation_requests_response}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        request=inline_serializer(
            name='NewBulkOrderCancellationRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(default=1, help_text='Shop number'),
                'requests': NewOrderCancellationReversalSerializer(many=True),
            }),
        responses={200: inline_serializer(
            name='OrderCancellationRequestsResponseSerializer',
            fields={'cancellationrequests': NewOrderCancellationReversalSerializer(many=True)}),
        },
        examples=[
            OpenApiExample(
                name='Reject a cancellation request for multiple items',
                value={
                    "shop_no": 1,
                    "requests": [
                        {
                            "order_id": "20190228-0000011",
                            "undone": "T",
                            "reason_type": "I",
                            "display_reject_reason": "T",
                            "reject_reason": "Already been producing customized products.",
                            "order_item_code": [
                                "20190228-0000011-01",
                                "20190228-0000011-02"
                            ]
                        },
                        {
                            "order_id": "20190228-0000022",
                            "undone": "T",
                            "reason_type": "I",
                            "order_item_code": [
                                "20190228-0000022-01",
                                "20190228-0000022-02"
                            ]
                        }
                    ]
                },
                request_only=True),
            OpenApiExample(
                name='Reject a cancellation request for multiple items response',
                value={
                    "cancellationrequests": [
                        {
                            "shop_no": 1,
                            "order_id": "20190228-0000011",
                            "undone": "T",
                            "order_item_code": [
                                "20190228-0000011-01",
                                "20190228-0000011-02"
                            ]
                        },
                        {
                            "shop_no": 1,
                            "order_id": "20190228-0000022",
                            "undone": "T",
                            "order_item_code": [
                                "20190228-0000022-01",
                                "20190228-0000022-02"
                            ]
                        }
                    ]
                },
                response_only=True),
        ],
        summary="Reject a cancellation request for multiple items",
        parameters=[

        ],
        description="""You can change the status of the cancellation request for a particular stock of the order 
requested to be canceled. \n
You can reject the application and enter the reason. \n
You can request cancellation of several cases at the same time with ,(comma).""")
    def update(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid requests format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if not isinstance(request_data, list) or not request_data:
            return base_response_error(message="Requests expect to be a list of items. (parameter.requests)",
                                       status=status.HTTP_400_BAD_REQUEST)
        response_data = []

        with transaction.atomic():
            for data in request_data:
                cancellation_serializer = NewOrderCancellationReversalSerializer(data=data)

                if not cancellation_serializer.is_valid():
                    return base_response_error(
                        message=list(cancellation_serializer.errors.values())[0][0],
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)
                cancellation_serializer.save()
                response_data.append(cancellation_serializer.data)

        return Response({'cancellationrequests': response_data})
