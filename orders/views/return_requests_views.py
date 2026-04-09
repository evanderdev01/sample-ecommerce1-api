from django.db import transaction
from drf_spectacular.utils import extend_schema, inline_serializer, OpenApiExample
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, mixins

from orders.models.orders_models import OrderProduct
from orders.serializers.return_serializers import OrderReturnRequestSerializer, NewOrderReturnReversalSerializer

from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Returnrequests'])
class ReturnRequestViewSet(mixins.RetrieveModelMixin, GenericViewSet):
    queryset = OrderProduct.objects.all()
    # serializer_class = OrderCancellationRequestSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
    }

    # def get_serializer_class(self):
    #     if self.action == 'create':
    #         return CancellationCreateSerializer
    #     return super().get_serializer_class()

    lookup_field = 'claim_code'

    @extend_schema(
        methods=['POST'],
        request=inline_serializer(
            name='BulkOrderReturnRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1),
                'requests': OrderReturnRequestSerializer(many=True)
            }),
        responses={201: inline_serializer(name='BulkOrderReturnRequestResponseSerializer', fields={
            'returnrequests': OrderReturnRequestSerializer(many=True)
        })},
        examples=[
            OpenApiExample(name='Create a return request for multiple items', value={
                "shop_no": 1,
                "requests": [
                    {
                        "order_id": "20190228-0000011",
                        "items": [
                            {
                                "order_item_code": "20190228-0000011-01",
                                "quantity": 1
                            },
                            {
                                "order_item_code": "20190228-0000011-02",
                                "quantity": 3
                            }
                        ],
                        "request_pickup": "F",
                        "pickup": None,
                        "tracking_no": "00001125",
                        "shipping_company_name": "Fast Express",
                        "reason_type": "A",
                        "reason": "Change of mind",
                        "refund_bank_name": "Global Bank",
                        "refund_bank_code": None,
                        "refund_bank_account_no": "000000111111",
                        "refund_bank_account_holder": "John Doe"
                    },
                    {
                        "order_id": "20190228-0000022",
                        "items": [
                            {
                                "order_item_code": "20190228-0000022-01",
                                "quantity": 2
                            },
                            {
                                "order_item_code": "20190228-0000022-02",
                                "quantity": 2
                            }
                        ],
                        "reason_type": "A",
                        "reason": "Change of mind",
                        "request_pickup": "T",
                        "tracking_no": None,
                        "shipping_company_name": None,
                        "pickup": {
                            "name": "John Doe",
                            "phone": "02-0000-0000",
                            "cellphone": "010-0000-0000",
                            "zipcode": "123-456",
                            "address1": "Sindaebang dong Dongjak-gu, Seoul, Republic of Korea",
                            "address2": "Professional Construction Hall"
                        },
                        "refund_bank_name": None,
                        "refund_bank_code": "bank_82",
                        "refund_bank_account_no": "000000111111",
                        "refund_bank_account_holder": "John Doe"
                    }
                ]
            }, request_only=True),
            OpenApiExample(
                name='Create a return request for multiple items response',
                value={
                    "returnrequests": [
                        {
                            "shop_no": 1,
                            "order_id": "20190228-0000011",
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
                    ]
                },
                response_only=True),
        ],
        summary="Create a return request for multiple items",
        description="""You can request a return.

If it's the reason for the return and the account refund, you can enter the account number to be refunded. \n
You can request multiple returns at the same time with ,(comma)."""
    )
    def create(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid requests format", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        return_serializers = OrderReturnRequestSerializer(data=request_data, many=True)
        if not return_serializers.is_valid():
            for idx, errors in enumerate(return_serializers.errors):
                if errors:
                    return base_response_error(
                        message=list(errors.values())[0][0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            with transaction.atomic():
                return_requests_response = return_serializers.save()
        except Exception as ex:
            print("Error create a return request for multiple items:", ex)
            return base_response_error(message="An error occur when create a return request for multiple items",
                                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'returnrequests': return_requests_response}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        request=inline_serializer(
            name='NewBulkOrderReturnRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'requests': NewOrderReturnReversalSerializer(many=True)
            }
        ),
        responses={200: inline_serializer(
            name='NewBulkOrderReturnRequestResponseSerializer',
            fields={
                'returnrequests': NewOrderReturnReversalSerializer(many=True)
            }
        )},
        examples=[
            OpenApiExample(
                name='Reject a return request for multiple items',
                value={
                    "shop_no": 1,
                    "requests": [
                        {
                            "order_id": "20190228-0000011",
                            "undone": "T",
                            "reason_type": "I",
                            "reason": None,
                            "display_reject_reason": "T",
                            "reject_reason": "It could not be returned because its return due has been over.",
                            "order_item_code": [
                                "20190228-0000011-01",
                                "20190228-0000011-02"
                            ]
                        },
                        {
                            "order_id": "20190228-0000022",
                            "undone": "T",
                            "reason_type": "I",
                            "reason": None,
                            "display_reject_reason": "F",
                            "reject_reason": None,
                            "order_item_code": [
                                "20190228-0000022-01",
                                "20190228-0000022-02"
                            ]
                        }
                    ]
                },
                request_only=True
            ),
            OpenApiExample(
                name='Reject a return request for multiple items response',
                value={
                    "returnrequests": [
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
                    ]
                },
                response_only=True
            ),
        ],
        summary="Reject a return request for multiple items",
        parameters=[

        ],
        description="""You can change the status of a return request for a specific stock of the order for which 
the return has been requested. \n
You can reject the application and enter the reason. \n
, (comma) allows multiple return requests to be rejected at the same time.""")
    def update(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid requests format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        return_serializers = NewOrderReturnReversalSerializer(data=request_data, many=True)
        if not return_serializers.is_valid():
            for idx, errors in enumerate(return_serializers.errors):
                if errors:
                    return base_response_error(
                        message=list(errors.values())[0][0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            with transaction.atomic():
                return_requests_response = return_serializers.save()
        except Exception as ex:
            print("Error reject a return request for multiple items: ", ex)
            return base_response_error(message="An error occur when reject a return request for multiple items",
                                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({'returnrequests': return_requests_response}, status=status.HTTP_200_OK)
