from django.db import transaction
from drf_spectacular.utils import extend_schema, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, mixins

from orders.models.orders_models import OrderProduct
from orders.serializers.shipments_serializers import (
    ShipmentCreateSerializer, ShipmentUpdateSerializer
)
from sample_ecommerce_api.utils import base_response_error


# # Create your views here.
@extend_schema(tags=['Shipments'])
class ShipmentsViewSet(mixins.RetrieveModelMixin, GenericViewSet):
    queryset = OrderProduct.objects.all()
    # serializer_class = Shipments
    authentication_classes = [OAuth2Authentication] 
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "POST": [["write_order", "write_delivery"]],
        "PUT": [["write_order", "write_delivery"]],
    }

    def get_serializer_class(self):
        if self.action == 'create':
            return ShipmentCreateSerializer
        if self.action == 'update':
            return ShipmentUpdateSerializer
        return super().get_serializer_class()

    @extend_schema(
        methods=['POST'],
        # request=BulkShipmentCreateSerializer,
        request=inline_serializer(
            name='BulkShipmentCreateSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1),
                'requests': ShipmentCreateSerializer(many=True)
            }),
        responses={201: inline_serializer(
            name='BulkShipmentCreateResponseSerializer',
            fields={
                'shipments': ShipmentCreateSerializer(many=True)
            }
        )},
        summary="Create shipping information for multiple orders",
        description="""You can register the invoice number for multiple orders and change it to the waiting or 
in-flight status."""
    )
    def create(self, request):
        data = request.data.get('requests')
        if not data:
            return base_response_error(
                message="Invalid request format", status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        # serializer = BulkShipmentCreateSerializer(data=request.data)
        # if serializer.is_valid():
        #     responses = []
        #     for request_data in serializer.validated_data['requests']:
        shipment_serializers = ShipmentCreateSerializer(data=data, many=True)

        if not isinstance(data, list) or not data:
            return base_response_error(message="Requests expect to be a list of items. (parameter.requests)",
                                       status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if not shipment_serializers.is_valid():
            for idx, errors in enumerate(shipment_serializers.errors):
                if errors:
                    error = list(errors.values())[0]
                    if isinstance(error, dict):
                        error = list(error.values())
                    return base_response_error(
                        message=error[0].replace("parameter.", f"parameter[{idx}]."),
                        status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        shipment_serializers.save()

        # if not shipment_serializers.is_valid():
        #
        #     order_id = request_data['order_id']
        #     order_items = OrderProduct.objects.filter(ono=order_id)
        #     shipment_serializer = ShipmentCreateSerializer(data=request_data,
        #                                                    context={'order_id': order_id, 'order_items': order_items})
        #     if shipment_serializer.is_valid():
        #         shipment_serializer.save()
        #         responses.append(shipment_serializer.data)
        return Response({'shipments': shipment_serializers.data}, status=status.HTTP_201_CREATED)

    @extend_schema(
        methods=['PUT'],
        request=inline_serializer(
            name='BulkShipmentUpdateSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1),
                'requests': ShipmentUpdateSerializer(many=True)
            }
        ),
        summary="Update multiple order shippings",
        parameters=[
            
        ],
        responses={200: inline_serializer(
            name='ShipmentUpdateResponseSerializer', fields={
                'shipments': ShipmentUpdateSerializer(many=True)
            })},
        description="""You can change the order status or modify the invoice number for multiple delivery numbers.
The shipping number can only be issued by registering the invoice number through Create ships.""")
    def update(self, request):
        data_shipments = request.data.get('requests')
        if not data_shipments:
            return base_response_error(message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if not isinstance(data_shipments, list) or not data_shipments:
            return base_response_error(message="Requests expect to be a list of items. (parameter.requests)",
                                       status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        responses = []
        with transaction.atomic():
            for shipment in data_shipments:
                serializer = ShipmentUpdateSerializer(data=shipment)
                if not serializer.is_valid():
                    return base_response_error(
                        message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

                serializer.update(None, serializer.validated_data)
                responses.append(serializer.data)
        return Response({'shipments': responses})

