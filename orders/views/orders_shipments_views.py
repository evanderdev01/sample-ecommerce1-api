from django.db import transaction
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer, OpenApiExample
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from collections import defaultdict
from orders.models.orders_models import OrderProduct
from orders.serializers.orders_shipments_serializers import (
    OrderShipmentSerializer, OrderShipmentCreateSerializer, OrderShipmentRetrieveAfterSaveSerializer,
    OrderShipmentUpdateSerializer
)
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Orders shipments'])
class OrderShipmentViewSet(GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = OrderShipmentSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order", "read_delivery"]],
        "POST": [["write_order", "write_delivery"]],
        "PUT": [["write_order", "write_delivery"]],
        "DELETE": [["write_order", "write_delivery"]],
    }

    lookup_field = 'shipping_code'

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderShipmentCreateSerializer
        if self.action == 'update':
            return OrderShipmentUpdateSerializer
        if self.action == 'destroy':
            return OrderShipmentRetrieveAfterSaveSerializer
        return super().get_serializer_class()

    @extend_schema(
        methods=['GET'],
        summary="Retrieve a list of shipping information of an order",
        parameters=[
            OpenApiParameter(
                name='order_id', type=str, location=OpenApiParameter.PATH,
                description='Order ID'),
        ],
        responses={200: inline_serializer(
            name='OrderShipmentListResponseSerializer',
            fields={'shipments': OrderShipmentSerializer(many=True)})},
        description="""You can look up the shipping numbers registered in your order as a list.

You can check the delivery number, order number, invoice number, etc. \n
In case of partial delivery, there may be several delivery numbers per order."""
    )
    def list_order_shipments(self, request, order_id):
        try:
            order_items = OrderProduct.objects.filter(ono=order_id).order_by('no')
            if not order_items.exists():
                raise OrderProduct.DoesNotExist()
        except Exception:
            return base_response_error(message='[order_id] is not found. (parameter.order_id)',
                                       status=status.HTTP_404_NOT_FOUND)
        shipping = self.get_queryset().only('dlv_code', 'ono', 'dlv_no', 'status').filter(ono=order_id)

        serializer = self.get_serializer(shipping, many=True, context={'order_items': order_items})

        shipments = serializer.data

        tracking_groups = defaultdict(list)
        for shipment in shipments:
            tracking_groups[shipment['tracking_no']].append(shipment)

        response_shipments = []
        for tracking_no, items in tracking_groups.items():
            first_item = items[0]
            shipment_entry = {
                'shop_no': first_item['shop_no'],
                'shipping_code': first_item['shipping_code'],
                'order_id': first_item['order_id'],
                'tracking_no': tracking_no,
                'tracking_no_updated_date': first_item['tracking_no_updated_date'],
                'shipping_company_code': first_item['shipping_company_code'],
                'items': first_item['items']
            }
            response_shipments.append(shipment_entry)

        return Response(data={'shipments': response_shipments}, status=status.HTTP_200_OK)

    @extend_schema(
        methods=['POST'],
        summary="Create an order shipping information",
        parameters=[
            OpenApiParameter(
                name='order_id', type=str, location=OpenApiParameter.PATH, description='Order ID'),
        ],
        request=OrderShipmentCreateSerializer,
        responses=OrderShipmentRetrieveAfterSaveSerializer(),
        examples=[
            OpenApiExample(
                name='Create an order shipping information',
                value={
                    "shop_no": 1,
                    "request": {
                        "tracking_no": "101080903",
                        "shipping_company_code": "0001",
                        "status": "shipping",
                        "order_item_code": [
                            "20180627-0000017-01",
                            "20180627-0000017-02"
                        ],
                        "shipping_code": "D-20180627-0000017-00",
                        # "carrier_id": 1
                    }
                },
                request_only=True),
            OpenApiExample(
                name='Create an order shipping information response',
                value={
                    "shipments": [
                        {
                            "shop_no": 1,
                            "shipping_code": "D-20180627-0000017-00",
                            "order_id": "20180627-0000017",
                            "status": "shipping",
                            "tracking_no": "101080903",
                            "shipping_company_code": "0001",
                            "order_item_code": [
                                "20180627-0000017-01",
                                "20180627-0000017-02"
                            ],
                            # "carrier_id": 1
                        }
                    ]
                },
                response_only=True)
        ],
        description="You can flag orders to indicate the shipping status such as Awaiting shipment or In-transit."
    )
    def create(self, request, order_id):
        request_data = request.data.get('request')
        if not request_data:
            return Response({"error": {"code": "422", "message": "Invalid request format."}},
                            status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        count_order = self.get_queryset().filter(ono=order_id).count()

        if count_order == 0:
            return Response(
                data={'message': '[order_id] is not found. (parameter.order_id)'},
                status=status.HTTP_404_NOT_FOUND
            )

        order_items = OrderProduct.objects.filter(ono=order_id).order_by('no')

        serializer = OrderShipmentCreateSerializer(
            data=request_data, context={'order_id': order_id, 'order_items': order_items}
        )

        if not serializer.is_valid():
            error_message = list(serializer.errors.values())[0][0]
            return Response(data={'message': error_message}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        with transaction.atomic():
            serializer.save()

        tracking_no = serializer.validated_data['dlv_code']
        shipping_instance = OrderProduct.objects.filter(ono=order_id, dlv_code=tracking_no).order_by('no')

        shipping_serializer = OrderShipmentRetrieveAfterSaveSerializer(
            shipping_instance, many=True, context={'order_items': order_items}
        )
        shipments = shipping_serializer.data
        response_shipments = []
        check_keys = {}

        for shipment in shipments:
            composite_key = f"{shipment['order_id']}-{shipment['tracking_no']}-{shipment['shipping_company_code']}"
            if composite_key in check_keys:
                response_shipments[check_keys[composite_key]]["order_item_code"].append(shipment["order_item_code"])
            else:
                new_entry = shipment.copy()
                new_entry["order_item_code"] = [shipment["order_item_code"]]
                response_shipments.append(new_entry)
                check_keys[composite_key] = len(response_shipments) - 1

        return Response(data={'shipments': response_shipments}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        summary="Update an order shipping",
        request=inline_serializer(
            name='OrderShipmentUpdateRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text='Shop number'),
                'request': OrderShipmentUpdateSerializer()}),
        responses=inline_serializer(name='OrderShipmentUpdateResponseSerializer',
                                    fields={'shipment': OrderShipmentRetrieveAfterSaveSerializer()}),
        # examples=[
        #     OpenApiExample(name='Update an order shipping', value={
        #         "shop_no": 1,
        #         "request": {
        #             "status": "shipping",
        #             # "status_additional_info": "Arrived at Sorting Hub",
        #             "tracking_no": None,
        #             "shipping_company_code": None
        #         }
        #     }, request_only=True),
        #     OpenApiExample(name='Update an order shipping response', value={
        #         "shipment": {
        #             "shop_no": 1,
        #             "status": "shipping",
        #             # "status_additional_info": "Arrived at Sorting Hub",
        #             "tracking_no": None,
        #             "shipping_company_code": None
        #         }
        #     }, response_only=True)
        # ],
        parameters=[
            OpenApiParameter(
                name='order_id', type=str, location=OpenApiParameter.PATH, description='Order ID'),
            OpenApiParameter(
                name='shipping_code', type=str, location=OpenApiParameter.PATH, description="Shipping code")
        ],
        description="You can update shipping information (shipping status, etc.).")
    def update(self, request, order_id, shipping_code):
        request_data = request.data.get('request')
        if not request_data:
            return Response({"error": {"code": "422", "message": "Invalid request format."}},
                            status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            order_items = OrderProduct.objects.filter(ono=order_id).order_by('no')
            if not order_items.exists():
                raise OrderProduct.DoesNotExist()
        except OrderProduct.DoesNotExist:
            return Response(
                data={'message': '[order_id] is not found. (parameter.order_id)'},
                status=status.HTTP_404_NOT_FOUND
            )

        shipping_code_prefix = f"D-{order_id}-"
        if not shipping_code.startswith(shipping_code_prefix):
            return Response(
                data={'message': "[shipping_code] is invalid format (must be D-{order_id}-00). "
                                 "(parameter.shipping_code)", 'code': 422},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        try:
            dlv_code_index = int(shipping_code.split('-')[-1])
        except (ValueError, IndexError):
            return Response(
                data={'message': "[shipping_code] is invalid format (must be D-{order_id}-00). "
                                 "(parameter.shipping_code)", 'code': 422},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        dlv_code_groups = defaultdict(list)
        for item in order_items:
            dlv_code_groups[item.dlv_code].append(item)

        try:
            target_group = list(dlv_code_groups.values())[dlv_code_index]
        except IndexError:
            return Response(
                data={'message': '[order_id] with [shipping_code] is not found. '
                                 '(parameter.order_id, parameter.shipping_code)'},
                status=status.HTTP_404_NOT_FOUND
            )

        for item in target_group:
            serializer = OrderShipmentUpdateSerializer(item, data=request_data, partial=True)
            if not serializer.is_valid():
                error = serializer.errors[0] if isinstance(serializer.errors, list) else \
                    list(serializer.errors.values())[0][0]
                return Response(data={'message': error}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            serializer.save()

        order_items = OrderProduct.objects.filter(ono=order_id).order_by('no')

        shipping_serializer = OrderShipmentRetrieveAfterSaveSerializer(
            target_group[0], context={'order_items': order_items})

        return Response(data={'shipment': shipping_serializer.data})

    @extend_schema(
        methods=['DELETE'],
        summary="Delete an order shipping",
        parameters=[
            OpenApiParameter(
                name='order_id', type=str, location=OpenApiParameter.PATH, description='Order ID'),
            OpenApiParameter(
                name='shipping_code', type=str, location=OpenApiParameter.PATH, description="Shipping code")
        ],
        examples=[
            OpenApiExample(
                name='Delete an order shipping response',
                response_only=True,
                value={
                    "shipment": {
                        "shop_no": 1,
                        "order_id": "20181203-0000021",
                        "shipping_code": "D-20181203-0000021-00",
                        "order_item_code": [
                            "20181203-0000021-01",
                            "20181203-0000021-02"
                        ]
                    }
                }),
        ],
        responses={200: inline_serializer(
            name='OrderShipmentDeleteResponseSerializer', fields={'shipment': serializers.DictField()})},
        description="""You can delete the tracking number registered with your order.
In case of partial delivery, there may be several delivery numbers per order.""")
    def destroy(self, request, order_id, shipping_code):
        try:
            shipping_index = int(shipping_code.split('-')[-1])

            order_items = OrderProduct.objects.filter(ono=order_id).order_by('no')

            if not order_items.exists():
                return Response(
                    data={
                        'message': '[order_id] with [shipping_code] is not found. '
                                   '(parameter.order_id, parameter.shipping_code)'},
                    status=status.HTTP_404_NOT_FOUND
                )

            shipping_code_prefix = f"D-{order_id}-"
            if not shipping_code.startswith(shipping_code_prefix):
                return Response(
                    data={'message': "[shipping_code] is invalid format (must be D-{order_id}-00). "
                                     "(parameter.shipping_code)", 'code': 422},
                    status=status.HTTP_422_UNPROCESSABLE_ENTITY
                )

            # Group by dlv_code
            dlv_code_groups = defaultdict(list)
            for item in order_items:
                dlv_code_groups[item.dlv_code].append(item)

            sorted_dlv_codes = sorted([code for code in dlv_code_groups.keys() if code is not None])
            if shipping_index >= len(sorted_dlv_codes):
                return Response(
                    data={'message': '[shipping_code] is not valid. (parameter.shipping_code)'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            target_dlv_code = sorted_dlv_codes[shipping_index]
            target_items = dlv_code_groups[target_dlv_code]

            # Delete dlv_code
            with transaction.atomic():
                for item in target_items:
                    item.dlv_code = None
                    item.dlv_no = None
                    item.status = 'PLACE'
                    item.dlv_status = 'PLACE'
                    item.save()

            order_item_codes = [f"{item.ono}-{item.no}" for item in target_items]
            response_data = {
                "shipment": {
                    "shop_no": 1,
                    "order_id": order_id,
                    "shipping_code": shipping_code,
                    "order_item_code": order_item_codes
                }
            }
            return Response(data=response_data, status=status.HTTP_200_OK)

        except Exception as ex:
            return Response(
                data={'message': 'An error occurred while trying to delete the shipment.', 'error': str(ex)},
                status=status.HTTP_400_BAD_REQUEST
            )
