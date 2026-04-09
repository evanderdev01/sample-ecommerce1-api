from django.db import transaction
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer, OpenApiExample
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, mixins

from orders.models.orders_models import OrderPayment, OrderProduct, Order
from orders.serializers.return_serializers import (
    ReturnSerializer, BulkOrderReturnSerializer, OrderReturnSerializer, OrderReturnUpdateSerializer
)
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Return'])
class ReturnViewSet(mixins.RetrieveModelMixin, GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = ReturnSerializer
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
            return BulkOrderReturnSerializer
        return super().get_serializer_class()

    lookup_field = 'claim_code'

    @extend_schema(
        methods=['GET'],
        summary="Retrieve a return",
        parameters=[
            OpenApiParameter(name='claim_code', type=str, location=OpenApiParameter.PATH)

        ],
        responses={200: inline_serializer(name='ReturnRetrieveSerializer', fields={'return': ReturnSerializer()})},
        description="""You can view the return information for your order. Return number is required."""
    )
    def retrieve(self, request, claim_code):
        fields = request.query_params.get('fields')
        if fields:
            fields = fields.split(',')
        else:
            fields = None
        data = {'claim_code': claim_code}

        if not claim_code.startswith('C'):
            return base_response_error(
                message=f"[Claim_code] {claim_code} is invalid format. (parameter.claim_code)",
                status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            order_id = claim_code[1:]  # Remove the 'C' prefix to get the order_id

            # Check if order_id exists
            order = Order.objects.filter(ono=order_id).first()
            if not order:
                return base_response_error(
                    message=f"[order_id] {order_id} is not found. (parameter.order_id)",
                    status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        except ValueError:
            return base_response_error(
                message=f"[Claim_code] {claim_code} is invalid format. (parameter.claim_code)",
                status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        # Store the order object for later use

        # Find related OrderProduct items with specified statuses
        related_return_items = OrderProduct.objects.filter(ono=order_id,
                                                           status__in=['RETURN_REQUEST', 'RETURN_COLLECTING',
                                                                       'RETURN_COLLECT_DONE', 'RETURN_DONE',
                                                                       'RETURN_REJECT'])
        if not related_return_items.exists():
            return base_response_error(
                message="No items found with return request, done, or reject status in the order.",
                status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        # Find related OrderPayment items with specific conditions
        order_payments = OrderPayment.objects.filter(ono=order_id)

        # Apply additional filters to order_payments based on related_return_item_nos
        related_return_item_nos = [str(item.no) for item in related_return_items]
        filtered_order_payments = order_payments.filter(pno='@@').exclude(pno2='@@')

        # Filter to only include payments that reference the related return items
        valid_order_payments = []
        for payment in filtered_order_payments:
            payment_item_nos = payment.pno2.strip('@').split('@')
            if any(item_no in payment_item_nos for item_no in related_return_item_nos):
                valid_order_payments.append(payment)

        serializer = ReturnSerializer(
            data, fields=fields, context={
                'order': order,
                'related_return_items': related_return_items,
                'order_payments': order_payments,
                'filtered_order_payments': filtered_order_payments,
                'valid_order_payments': valid_order_payments
            })

        return Response({'return': serializer.data}, status=status.HTTP_200_OK)

    @extend_schema(
        methods=['POST'],
        request=inline_serializer(
            name='BulkOrderReturnSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'requests': OrderReturnSerializer(many=True)}
        ),
        responses={201: inline_serializer(
            name='BulkOrderReturnResponseSerializer', fields={'return': OrderReturnSerializer(many=True)})},
        examples=[
            OpenApiExample(
                name='Create multiple order returns',
                value={
                    "shop_no": 1,
                    "requests": [
                        {
                            "order_id": "20190228-0000011",
                            "status": "returned",
                            "reason": "Missing component",
                            "claim_reason_type": "D",
                            "add_memo_too": "T",
                            "recover_coupon": "T",
                            "recover_coupon_no": [
                                6073442924700000008,
                                6073442924700000009
                            ],
                            "recover_inventory": "T",
                            "refund_method_code": [
                                "F",
                                "T"
                            ],
                            "refund_bank_code": "bank_82",
                            "refund_bank_account_no": "000000111111",
                            "refund_bank_account_holder": "John Doe",
                            "pickup_completed": "T",
                            "items": [
                                {
                                    "order_item_code": "20190228-0000011-01",
                                    "quantity": 4
                                },
                                {
                                    "order_item_code": "20190228-0000011-02",
                                    "quantity": 4
                                }
                            ]
                        },
                        {
                            "order_id": "20190228-0000012",
                            "status": "returned",
                            "reason": "Delivery delayed",
                            "claim_reason_type": "B",
                            "add_memo_too": "T",
                            "recover_coupon": "T",
                            "recover_coupon_no": [
                                6073442924700000008,
                                6073442924700000009
                            ],
                            "recover_inventory": "T",
                            "refund_method_code": [
                                "F",
                                "T"
                            ],
                            "refund_bank_code": "bank_82",
                            "refund_bank_account_no": "000000111111",
                            "refund_bank_account_holder": "John Doe",
                            "pickup_completed": "T",
                            "items": [
                                {
                                    "order_item_code": "20190228-0000012-01",
                                    "quantity": 4
                                },
                                {
                                    "order_item_code": "20190228-0000012-02",
                                    "quantity": 4
                                }
                            ]
                        }
                    ]
                },
                request_only=True),
            OpenApiExample(
                name='Create multiple order returns response',
                value={
                    "return": [
                        {
                            "shop_no": 1,
                            "order_id": "20190228-0000011",
                            "status": "returned",
                            "claim_code": "C20190805-0000007",
                            "pickup_completed": "T",
                            "items": [
                                {
                                    "order_item_code": "20190228-0000011-01",
                                    "quantity": 4
                                },
                                {
                                    "order_item_code": "20190228-0000011-02",
                                    "quantity": 4
                                }
                            ]
                        },
                        {
                            "shop_no": 1,
                            "order_id": "20190228-0000012",
                            "status": "returned",
                            "claim_code": "C20190805-0000008",
                            "pickup_completed": "T",
                            "items": [
                                {
                                    "order_item_code": "20190228-0000012-01",
                                    "quantity": 4
                                },
                                {
                                    "order_item_code": "20190228-0000012-02",
                                    "quantity": 4
                                }
                            ]
                        }
                    ]
                },
                response_only=True),
        ],
        summary="Create multiple order returns",
        description="""The ability to return orders after multiple shipments.

If you process the return using the API, the refund will be processed until the refund is completed, but the PG 
cancellation will not proceed until the PG cancellation, so the solution must cancel the PG separately. \n
For partial returns, each refund amount will be automatically calculated and refunded."""
    )
    def create(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid requests format", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        return_serializers = OrderReturnSerializer(data=request_data, many=True)
        if not return_serializers.is_valid():
            for idx, errors in enumerate(return_serializers.errors):
                if errors:
                    error = list(errors.values())[0][0]
                    # if isinstance(error, list):
                    #     error = error[idx].replace("parameter.", f"parameter[{idx}].")
                    #     return base_response_error(
                    #         message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
                    if isinstance(error, dict):
                        error = error[list(error.keys())[0]]
                        error = error[0].replace("parameter.", f"parameter[{idx}].")

                        return base_response_error(
                            message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
                    error = error.replace("parameter.", f"parameter[{idx}].")
                    return base_response_error(
                        message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            with transaction.atomic():
                return_response = return_serializers.save()
        except Exception as ex:
            print("Error create multiple order returns:", ex)
            return base_response_error(
                message="An error occur when create multiple order returns.",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({'return': return_response}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        request=inline_serializer(
            name='BulkOrderReturnUpdateSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                'requests': OrderReturnUpdateSerializer(many=True)}),
        responses={200: inline_serializer(
            name='BulkOrderReturnUpdateResponseSerializer', fields={'return': OrderReturnUpdateSerializer(many=True)})},
        examples=[
            OpenApiExample(
                name='Update a return',
                value={
                    "shop_no": 1,
                    "requests": [
                        {
                            "order_id": "20190228-0000011",
                            "claim_code": "C20190313-0000001",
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
                            # "refund_method_code": [
                            #     "F",
                            #     "T"
                            # ],
                            "refund_bank_code": "bank_82",
                            "refund_bank_account_no": "000000111111",
                            "refund_bank_account_holder": "John Doe",
                            "recover_inventory": "T",
                            "request_pickup": None,
                            "pickup": None,
                            "undone": None,
                            "add_memo_too": None,
                            "undone_reason_type": None,
                            "undone_reason": None,
                            "expose_order_detail": None,
                            "exposed_undone_reason": None
                        },
                        {
                            "order_id": "20190228-0000012",
                            "claim_code": "C20190313-0000002",
                            "status": "processing",
                            "pickup_completed": "T",
                            "carrier_id": None,
                            "return_invoice_no": None,
                            "return_shipping_company_name": None,
                            "return_invoice_success": None,
                            "return_invoice_fail_reason": None,
                            "items": [
                                {
                                    "order_item_code": "20190228-0000012-01"
                                },
                                {
                                    "order_item_code": "20190228-0000012-02"
                                }
                            ],
                            # "refund_method_code": [
                            #     "F",
                            #     "T"
                            # ],
                            "refund_bank_code": "bank_82",
                            "refund_bank_account_no": "000000111111",
                            "refund_bank_account_holder": "John Doe",
                            "recover_inventory": "T",
                            "request_pickup": None,
                            "pickup": None,
                            "undone": None,
                            "add_memo_too": None,
                            "undone_reason_type": None,
                            "undone_reason": None,
                            "expose_order_detail": None,
                            "exposed_undone_reason": None
                        }
                    ]
                },
                request_only=True),
            OpenApiExample(
                name='Update a return response',
                value={
                    "return": [
                        {
                            "shop_no": 1,
                            "order_id": "20190228-0000011",
                            "claim_code": "C20190228-0000001",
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
                        },
                        {
                            "shop_no": 1,
                            "order_id": "20190228-0000012",
                            "claim_code": "C20190228-0000002",
                            "status": "processing",
                            "pickup_completed": "T",
                            "return_invoice_no": None,
                            "return_shipping_company_name": None,
                            "return_invoice_success": None,
                            "return_invoice_fail_reason": None,
                            "items": [
                                {
                                    "order_item_code": "20190228-0000012-01"
                                },
                                {
                                    "order_item_code": "20190228-0000012-02"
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
                    ]
                },
                response_only=True),
        ],
        summary="Update a return",
        parameters=[

        ],
        description="""You can edit a specific order for which a return has been requested.

You can withdraw a return request, enter a reason for withdrawal and restore inventory. \n
Should a collection request submitted be no longer valid, you must contact the courier directly to cancel the 
request.""")
    def update(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid requests format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        return_serializers = OrderReturnUpdateSerializer(data=request_data, many=True)
        if not return_serializers.is_valid():
            for idx, errors in enumerate(return_serializers.errors):
                if errors:
                    error = list(errors.values())[0][0]
                    # if isinstance(error, list):
                    #     error = error[idx].replace("parameter.", f"parameter[{idx}].")
                    #     return base_response_error(
                    #         message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
                    if isinstance(error, dict):
                        error = error[list(error.keys())[0]]
                        error = error[0].replace("parameter.", f"parameter[{idx}].")

                        return base_response_error(
                            message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
                    error = error.replace("parameter.", f"parameter[{idx}].")
                    return base_response_error(
                        message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            with transaction.atomic():
                return_response = return_serializers.save()
        except Exception as ex:
            print("Error update multiple order returns:", ex)
            return base_response_error(
                message="An error occur when update multiple order returns.",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({'return': return_response}, status=status.HTTP_200_OK)
