from rest_framework import  viewsets, status, serializers
from rest_framework.response import Response
from collections import defaultdict
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from orders.models.orders_models import OrderProduct
from orders.serializers.orders_receivers_serializers import OrderReceiversSerializer, OrderReceiversUpdateSerializer


@extend_schema(tags=['Orders receivers'])
class OrderReceiverViewSet(viewsets.GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = OrderReceiversSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
        "DELETE": [["write_order"]],
    }

    @extend_schema(
        operation_id="retrieve_a_list_of_recipients_of_an_order",
        methods=['GET'],
        summary="Retrieve a list of recipients of an order",
        description="""You can view recipient information for a specific order as a list.
You can check the recipient's name, mobile phone number, address, etc.
In the case of partial delivery or split delivery, there may be multiple recipients for an order.""",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
        ],
        responses={200: inline_serializer(
            name='OrderReceiversResponseSerializer', fields={'receivers': OrderReceiversSerializer(many=True)})})
    def list_receivers(self, request, order_id):
        try:
            order_instances = self.get_queryset().filter(ono=order_id)
            if not order_instances.exists():
                return Response(
                    data={'message': '[order_id] is not found. (parameter.order_id)'},
                    status=status.HTTP_404_NOT_FOUND
                )
        except OrderProduct.DoesNotExist:
            return Response(
                data={'message': '[order_id] is not found. (parameter.order_id)'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = OrderReceiversSerializer(order_instances, many=True)
        unique_receivers = {}
        for receiver in serializer.data:
            key = (
                receiver['name'],
                receiver['phone'],
                receiver['cellphone'],
                receiver['zipcode'],
                receiver['address1'],
                receiver['address2']
            )
            unique_receivers[key] = receiver

        # Return the unique receivers as a list
        return Response({'receivers': list(unique_receivers.values()), 'status': status.HTTP_200_OK})

    @extend_schema(methods=['PUT'], summary="Update order recipients",
                   operation_id='update_order_recipients',
                   description="""You can modify the recipient information for a specific order. \n
For multiple delivery orders, the recipient's safety number cannot be modified. \n
You can modify the recipient's name, recipient's mobile phone, etc.""",
                   parameters=[OpenApiParameter(name="order_id", type=str, location=OpenApiParameter.PATH),],
                   request=inline_serializer(
                       name='OrderReceiversUpdateRequestSerializer',
                       fields={
                           'shop_no': serializers.IntegerField(required=False, default=1, help_text='Shop number'),
                           'requests': OrderReceiversUpdateSerializer(many=True)}),
                   responses={200: inline_serializer(
                       name='OrderReceiversUpdateResponseSerializer',
                       fields={'receivers': OrderReceiversUpdateSerializer(many=True)})})
    def update_recipients(self, request, order_id=None):
        request_data = request.data.get('requests')
        if not request_data:
            return Response({"error": {"code": "422", "message": "Invalid requests format."}},
                            status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if not isinstance(request_data, list) or not len(request_data) == 1:
            return Response({"error": {"code": "422", "message": "Requests expect a list of 1 item. "
                                                                 "(parameter.requests)"}},
                            status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        request_data = request_data[0]

        try:
            order_instances = self.get_queryset().filter(ono=order_id)
            if not order_instances.exists():
                return Response(
                    data={'message': '[order_id] is not found. (parameter.order_id)'},
                    status=status.HTTP_404_NOT_FOUND
                )
        except OrderProduct.DoesNotExist:
            return Response(
                data={'message': '[order_id] is not found. (parameter.order_id)'},
                status=status.HTTP_404_NOT_FOUND
            )

        errors = []
        first_instance = None
        for item in order_instances:
            serializer = OrderReceiversUpdateSerializer(item, data=request_data, partial=True)
            if not serializer.is_valid():
                if serializer.errors not in errors:
                    errors.append(serializer.errors)
            else:
                serializer.save()
                if first_instance is None:
                    first_instance = serializer.instance

        if errors:
            return Response(
                data={'message': 'There were errors updating some recipients.', 'errors': errors},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        response_serializer = OrderReceiversSerializer(first_instance)
        return Response({'receivers': [response_serializer.data], 'status': status.HTTP_200_OK})
    
    @extend_schema(
        methods=['PUT'],
        summary="Update shipping information",
        operation_id='update_shipping_info',
        responses={200: inline_serializer(
            name='OrderReceiversUpdateShipmentResponseSerializer',
            fields={'receiver': OrderReceiversUpdateSerializer()})},
        request=inline_serializer(
            name='OrderReceiversUpdateShipmentRequestSerializer',
            fields={
                'shop_no': serializers.IntegerField(required=False, default=1, help_text='Shop number'),
                'request': OrderReceiversUpdateSerializer()}),

        description="""You can modify the shipping information for a specific order and shipping code.""",
        parameters=[
            OpenApiParameter(name="order_id", type=str, location=OpenApiParameter.PATH),
            OpenApiParameter(name="shipping_code", type=str, location=OpenApiParameter.PATH)
        ]
    )
    def update_shipping(self, request, order_id=None, shipping_code=None):
        request_data = request.data.get('request', None)
        if not request_data:
            return Response({"error": {"code": "422", "message": "Invalid request format."}},
                            status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            order_items = self.get_queryset().filter(ono=order_id)
            if not order_items.exists():
                return Response(
                    data={'message': '[order_id] is not found. (parameter.order_id)'},
                    status=status.HTTP_404_NOT_FOUND
                )
        except OrderProduct.DoesNotExist:
            return Response(
                data={'message': '[order_id] is not found. (parameter.order_id)'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Validate shipping code format
        shipping_code_prefix = f"D-{order_id}-"
        if not shipping_code.startswith(shipping_code_prefix):
            return Response(
                data={'message': "[shipping_code] is invalid format (must be D-{order_id}-00). "
                                 "(parameter.shipping_code)", "code": 422},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        try:
            dlv_code_index = int(shipping_code.split('-')[-1])
        except (ValueError, IndexError):
            return Response(
                data={'message': "[shipping_code] is invalid format (must be D-{order_id}-00). "
                                 "(parameter.shipping_code)", "code": 422},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        # Group order items by dlv_code (tracking_no)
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
            serializer = OrderReceiversUpdateSerializer(item, data=request_data, partial=True)
            if not serializer.is_valid():
                error = list(serializer.errors.values())[0][0] if serializer.errors else 'Unknown error'
                return Response(data={'message': error}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            serializer.save()

        shipping_serializer = OrderReceiversSerializer(target_group, many=True)

        return Response(data={'receiver': shipping_serializer.data[0], 'status': status.HTTP_200_OK})