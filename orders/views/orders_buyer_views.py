from rest_framework import status, serializers
from rest_framework.viewsets import GenericViewSet
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer

from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements

from orders.models.orders_models import Order, OrderStatLog
from orders.serializers.orders_buyer_serializers import OrderBuyerSerializer
from orders.utils.utils import order_buyer_field_mapping
from utils.base_serializer import BaseFieldsParamsSerializer
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Orders buyer'])
class OrderBuyerViewSet(GenericViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderBuyerSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
        "DELETE": [["write_order"]],
    }

    @extend_schema(
        operation_id="retrieve_order_buyer",
        methods=['GET'],
        summary="Retrieve an order buyer",
        description="A resource about a customer's name, contact information, and address.",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve orders with fields parameter.',
                             examples=[
                                 OpenApiExample(
                                     name='Example 1: Retrieve order buyer using fields parameter',
                                     value='shop_no,name,email'),
                                 OpenApiExample(
                                     name='Example 2:Retrieve customer details of an order',
                                     value='')]
                             )],

        responses={200: inline_serializer(
            name='OrderBuyerResponseSerializer', fields={'buyer': OrderBuyerSerializer()}, )})
    # @action(detail=False, methods=['get'], url_path='buyer', url_name='retrieve_order_buyer')
    def retrieve_buyer(self, request, order_id):
        try:
            params = BaseFieldsParamsSerializer(data=request.query_params)
            if not params.is_valid():
                return base_response_error(
                    message=list(params.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            fields = params.validated_data.get('fields', None)
            if fields:
                model_fields = [order_buyer_field_mapping[field]
                                for field in fields if field in order_buyer_field_mapping]
                order = self.get_queryset().only(*model_fields).get(ono=order_id)
            else:
                order = self.get_queryset().only(*list(order_buyer_field_mapping.values())).get(ono=order_id)

        except Exception as ex:
            print('Error retrieve order:', ex)
            return base_response_error(
                message='[order_id] is not found. (parameter.order_id)', status=status.HTTP_404_NOT_FOUND)

        try:
            order_log = OrderStatLog.objects.only('admin_no', 'admin_id').filter(
                ono=order_id).order_by('-reg_date').first()
            order_log = {
                'admin_no': order_log.admin_no,
                'admin_id': order_log.admin_id
            }
        except Exception as ex:
            # print('Error retrieve order log:', ex)
            order_log = {
                'admin_no': None,
                'admin_id': None
            }

        serializer = self.get_serializer(order, context={"order_log": order_log}, fields=fields)

        return Response(data={'buyer': serializer.data}, status=status.HTTP_200_OK)

    @extend_schema(methods=['PUT'], summary="Update customer information of an order",
                   operation_id='update_customer_information_of_an_order',
                   description="""You can modify the order information for a specific order.
You can modify the order name, the order holder's mobile phone, and so on.""",
                   parameters=[OpenApiParameter(name="order_id", type=str, location=OpenApiParameter.PATH),],
                   request=inline_serializer(name='OrderBuyerUpdateRequest', fields={
                        "shop_no": serializers.IntegerField(default=1, help_text='Shop number'),
                        'request': OrderBuyerSerializer()
                    }),
                   responses={200: inline_serializer(name='OrderBuyerUpdateResponse',
                                                     fields={'buyer': OrderBuyerSerializer()})})
    def put(self, request, order_id):
        try:

            data = request.data['request']
            fields = list(data.keys())
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            order_instance = self.get_queryset().get(ono=order_id)
        except Exception as ex:
            print('Error update order:', ex)
            return base_response_error(
                message='[order_id] is not found. (parameter.order_id)', status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(order_instance, data=data, partial=True, fields=fields)

        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        serializer.save()

        buyer_response = {
            'shop_no': 1,
            'order_id': order_id,
            **serializer.data
        }

        if 'customer_notification' in fields:
            buyer_response.update({'customer_notification': None})

        return Response({'buyer': buyer_response})

