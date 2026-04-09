from drf_spectacular.utils import extend_schema
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from shipping.models import *
from shipping.serializers import ShippingSerializer


# Create your views here.
@extend_schema(tags=['Shipping'])
class ShippingViewSet(GenericViewSet):
    queryset = DeliveryUrl.objects.all()
    serializer_class = ShippingSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_delivery"]],
        "POST": [["write_delivery"]],
        "PUT": [["write_delivery"]],
        "DELETE": [["write_delivery"]],
    }

    @extend_schema(
        methods=['GET'],
        summary="Retrieve shipping / return settings",
        parameters=[
            # OpenApiParameter(
            #     name='shop_no', type=int, location=OpenApiParameter.QUERY, required=False,
            #     description='Shop Number'),
        ],
        description="""You can check the information about the delivery method registered in the shopping mall as a 
list.
You can check the delivery method, delivery period, delivery fee, etc.""")
    def retrieve(self, request):
        shipping = self.get_queryset().filter(shop_no=1).values()

        serializer = self.get_serializer(shipping, many=True)
        return Response(data={'shipping': serializer.data, 'status': status.HTTP_200_OK})

    @extend_schema(
        methods=['POST'],
        summary="Update store shipping/return settings",
        parameters=[

        ],
        description="""You can modify the information about the delivery method registered in the shopping mall.

You can check the delivery method, delivery period, etc."""
    )
    def update(self, request, pk):
        return Response(data={'shipping': 'ok'})
