from django.db import transaction
from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer, OpenApiExample
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, mixins

from orders.models.orders_models import OrderProduct, Order, OrderPayment
from orders.serializers.cancellation_serializers import (
    OrderCancellationSerializer, CancellationSerializer, OrderCancellationReversalSerializer
)
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Cancellation'])
class CancellationViewSet(mixins.RetrieveModelMixin, GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = CancellationSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
        "DELETE": [["write_order"]],
    }

    lookup_field = 'claim_code'

    @extend_schema(
        methods=['GET'],
        summary="Retrieve an order cancellation",
        parameters=[
            OpenApiParameter(name='claim_code', type=str, location=OpenApiParameter.PATH)

        ],
        responses={200: inline_serializer(
            name='CancellationRetrieveResponseSerializer', fields={'cancellation': CancellationSerializer()})},
        description="""You can inquire about the details of the cancellation completed or in progress. \n
You can check the refund method, refund amount, and reason for withdrawal."""
    )
    def retrieve(self, request, claim_code):
        fields = request.query_params.get('fields')
        if fields:
            fields = fields.split(',')
        else:
            fields = None

        try:
            if not claim_code.startswith('C'):
                return base_response_error(
                    message=f"[Claim_code] {claim_code} is invalid format. (parameter.claim_code)",
                    status=status.HTTP_422_UNPROCESSABLE_ENTITY)

            parts = claim_code[1:].split('-')
            order_id = '-'.join(parts[:-1])
            order_cancel_id = parts[-1]
        except (ValueError, IndexError):
            return base_response_error(
                message=f"[Claim_code] {claim_code} is invalid format. (parameter.claim_code)",
                status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            order = Order.objects.get(ono=order_id)
            order_payments = OrderPayment.objects.filter(
                ~Q(type="1", stat="3"), ono=order_id, no=order_cancel_id).first()
        except Exception:
            return base_response_error(
                message=f"[Claim_code] {claim_code} is not found. (parameter.claim_code)",
                status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        # Find related OrderProduct items with specified statuses
        related_cancel_items = OrderProduct.objects.filter(
            ono=order_id, status__in=['CANCEL_REQUEST', 'CANCEL_DONE', 'CANCEL_REJECT'])
        if not related_cancel_items.exists():
            return base_response_error(
                message="No items found with cancellation request, done, or reject status in the order.",
                status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        # Find related OrderPayment items with specific conditions

        # Apply additional filters to order_payments based on related_cancel_item_nos
        # related_cancel_item_nos = [str(item.no) for item in related_cancel_items]
        # filtered_order_payments = order_payments.filter(pno='@@', pno2__contains='@')

        # # Filter to only include payments that reference the related cancel items
        # valid_order_payments = []
        # for payment in filtered_order_payments:
        #     payment_item_nos = payment.pno2.strip('@').split('@')
        #     if any(item_no in payment_item_nos for item_no in related_cancel_item_nos):
        #         valid_order_payments.append(payment)

        serializer = CancellationSerializer(
            data={'claim_code': claim_code},
            fields=fields,
            context={
                "order": order,
                "related_cancel_items": related_cancel_items,
                "order_payments": order_payments
            })
        serializer.is_valid()
        return Response({'cancellation': serializer.data}, status=status.HTTP_200_OK)

    @extend_schema(
        methods=['POST'],
        request=inline_serializer(
            name='BulkOrderCancellationCreateSerializer',
            fields={
                'shop_no': serializers.IntegerField(default=1, help_text='Shop number'),
                'requests': OrderCancellationSerializer(many=True)}),
        responses={201: inline_serializer(
            name='OrderCancellationCreateResponseSerializer',
            fields={'cancellation': OrderCancellationSerializer(many=True)}
        )},
        examples=[
            OpenApiExample(
                name='Create multiple order cancellations',
                value={
                    "shop_no": 1,
                    "requests": [
                        {
                            "order_id": "20190228-0000011",
                            "status": "canceled",
                            "reason": "Damaged product",
                            "claim_reason_type": "I",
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
                            "status": "canceled",
                            "reason": "Damaged product",
                            "claim_reason_type": "I",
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
                request_only=True
            ),
            OpenApiExample(
                name='Create multiple order cancellations response',
                value={
                    "cancellation": [
                        {
                            "shop_no": 1,
                            "order_id": "20190228-0000011",
                            "status": "canceled",
                            "claim_code": "C20190805-0000007",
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
                            "status": "canceled",
                            "claim_code": "C20190805-0000008",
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
                response_only=True,
            ),
        ],

        summary="Create multiple order cancellations",
        description="""You can cancel multiple orders before shipping.

If you cancel using the API, the refund is completed, but the PG is not canceled, and you have to cancel the PG 
separately. \n
In case of partial cancellation, each refund amount will be automatically calculated and refunded."""
    )
    def create(self, request):
        request_data = request.data.get('requests')
        if not request_data:
            return base_response_error(message="Invalid request format", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if not isinstance(request_data, list) or not request_data:
            return base_response_error(message="Requests expect to be a list of items. (parameter.requests)",
                                       status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        cancellation_serializers = OrderCancellationSerializer(
            data=request_data, many=True)

        if not cancellation_serializers.is_valid():
            for idx, errors in enumerate(cancellation_serializers.errors):
                if errors:
                    return base_response_error(
                        message=list(errors.values())[0][0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            with transaction.atomic():
                cancellation_response = cancellation_serializers.save()
        except Exception as ex:
            print("Error occur when creating multiple cancellations: ", ex)
            return base_response_error(
                message="An error occur when trying to create cancellation.",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'cancellation': cancellation_response}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        request=inline_serializer(name='BulkOrderCancellationReversalSerializer', fields={
            'shop_no': serializers.IntegerField(default=1, help_text='Shop number'),
            'requests': OrderCancellationReversalSerializer(many=True)}),
        responses={200: inline_serializer(
            name='OrderCancellationUpdateResponseSerializer',
            fields={'cancellation': OrderCancellationReversalSerializer(many=True)}
        )},
        examples=[
            OpenApiExample(
                name='Change cancellation details in bulk',
                value={
                    "shop_no": 1,
                    "requests": [
                        {
                            "order_id": "20190805-0000011",
                            "claim_code": "C20190805-0000007",
                            "recover_inventory": "T",
                            "undone": "T",
                            "add_memo_too": "F",
                            "undone_reason_type": "A",
                            "undone_reason": "Change of mind",
                            "expose_order_detail": "T",
                            "exposed_undone_reason": "Dear customer, It has been undone as discussed. Thank you."
                        },
                        {
                            "order_id": "20190805-0000012",
                            "claim_code": "C20190805-0000008",
                            "recover_inventory": "T",
                            "undone": "T",
                            "add_memo_too": "F",
                            "undone_reason_type": "A",
                            "undone_reason": "Change of mind",
                            "expose_order_detail": "F",
                            "exposed_undone_reason": None
                        }
                    ]
                },
                request_only=True,
            ),
            OpenApiExample(
                name='Change cancellation details in bulk response',
                value={
                    "cancellation": [
                        {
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
                        },
                        {
                            "shop_no": 1,
                            "order_id": "20190805-0000012",
                            "claim_code": "C20190805-0000008",
                            "recover_inventory": "T",
                            "items": [
                                {
                                    "order_item_code": "20190805-0000012-01"
                                },
                                {
                                    "order_item_code": "20190805-0000012-02"
                                }
                            ],
                            "undone": "T",
                            "add_memo_too": "F",
                            "undone_reason_type": "A",
                            "undone_reason": "Change of mind",
                            "expose_order_detail": "F",
                            "exposed_undone_reason": None
                        }
                    ]
                },
                response_only=True,
            )
        ],
        summary="Change cancellation details in bulk",
        parameters=[

        ],
        description="""You can modify the cancellation status of your order.
You can withdraw the status of an order for which a cancellation has been received to the status before the 
cancellation was received. \n
You can modify the cancellation status of the order to withdraw the cancellation, restore the inventory, or enter 
the reason for the withdrawal. \n
The courier already picked it upIf the request has been delivered, but no collection is required, contact the courier 
directly to collect itYou need to cancel the request.""")
    def update(self, request):
        data = request.data.get('requests')
        if not data:
            return base_response_error(message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        cancel_serializers = OrderCancellationReversalSerializer(data=data, many=True)

        if not isinstance(data, list) or not data:
            return base_response_error(message="Requests expect to be a list of items. (parameter.requests)",
                                       status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        if not cancel_serializers.is_valid():
            for idx, errors in enumerate(cancel_serializers.errors):
                if errors:
                    return base_response_error(
                        message=list(errors.values())[0][0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            with transaction.atomic():
                cancel_response = cancel_serializers.save()
        except Exception as ex:
            print("Error occur when updating multiple cancellations: ", ex)
            return base_response_error(
                message="An error occur when trying to update multiples cancellations.",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'cancellation': cancel_response})
