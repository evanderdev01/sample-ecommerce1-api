from rest_framework import status, serializers
from rest_framework.viewsets import GenericViewSet, mixins
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer

from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements

from orders.serializers.orders_payment_serializers import OrderPaymentSerializer

from orders.models.orders_models import OrderPayment
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Orders payments'])
class OrderPaymentViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = OrderPayment.objects.all()
    serializer_class = OrderPaymentSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
        "DELETE": [["write_order"]],
    }

    @extend_schema(methods=['PUT'], summary="Update an order payment status",
                   operation_id='update_an_order_payment_status',
                   description="Admin can verify order payment.",

                   parameters=[OpenApiParameter(name="order_id", type=str, location=OpenApiParameter.PATH),
                               # OpenApiParameter(name='no', type=str, location=OpenApiParameter.PATH)
                               ],
                   request=inline_serializer(
                          name='OrderPaymentRequestSerializer',
                          fields={
                            'shop_no': serializers.IntegerField(required=False, default=1, help_text='Shop number'),
                            'request': OrderPaymentSerializer()
                          }
                   ),
                   responses={200: inline_serializer(
                       name='OrderPaymentResponseSerializer',
                       fields={'payment': OrderPaymentSerializer()})})
    def update(self, request, order_id):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            order_instance = self.get_queryset().get(ono=order_id, type=0)
        except Exception as ex:
            print('Error update order payment:', ex)
            return base_response_error(message='Order payment not found', status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(order_instance, data=data)

        if not serializer.is_valid():
            return base_response_error(message=list(serializer.errors.values())[0][0],
                                       status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        payment_response = serializer.save()

        return Response({'payment': payment_response})

