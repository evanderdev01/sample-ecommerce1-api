from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from store.models import PartnerShop
from store.serializers import PartnerShopSerializer
from sample_ecommerce_api.utils import base_response_error


# Create your views here.
@extend_schema(tags=['Store'])
class StoreViewSet(GenericViewSet):
    queryset = PartnerShop.objects.all()
    serializer_class = PartnerShopSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_store"]],
        "POST": [["write_store"]],
        "PUT": [["write_store"]],
        "DELETE": [["write_store"]],
    }
    lookup_field = 'shop_no'

    @extend_schema(
        methods=['GET'],
        summary="Retrieve store details",
        parameters=[
            OpenApiParameter(
                name='shop_no', type=int, location=OpenApiParameter.QUERY, required=True,
                description='Shop Number',
                examples=[
                    OpenApiExample(name='Default shop number', value='1'),
                ]),
        ],
        responses={200: inline_serializer(
            name='PartnerShopResponseSerializer', fields={'store': PartnerShopSerializer()})},
        description="You can check the information of the shopping mall.")
    def retrieve_store(self, request):
        try:
            shop_no = request.query_params.get('shop_no')
        except Exception as ex:
            print('Error retrieve store:', ex)
            return base_response_error(
                message='[shop_no] is required (parameter.shop_no)', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:

            stores = self.get_queryset().get(no=shop_no)
        except Exception as ex:
            print('Error retrieve store:', ex)
            return base_response_error(message='shop not found', status=status.HTTP_404_NOT_FOUND)
        serializer = self.get_serializer(stores)
        return Response(data={'store': serializer.data, 'status': status.HTTP_200_OK})

    # @extend_schema(
    #     methods=['GET'],
    #     summary="Retrieve all stores",
    #     description="You can check brief information of all shopping malls.")
    # def list(self, request):
    #     stores = self.get_queryset().only('no', 'title', 'cell')
    #     serializer = self.get_serializer(stores, many=True, retrieve_fields=['shop_no', 'title', 'phone'])
    #     return Response(data={'stores': serializer.data, 'status': status.HTTP_200_OK})
    #
    # @extend_schema(
    #     methods=['POST'],
    #     summary="Register as a store",
    #     description="Enter and register the company information you wish to store in the shopping mall."
    # )
    # def create(self, request):
    #     serializer = self.get_serializer(data=request.data)
    #
    #     if not serializer.is_valid():
    #         return base_response_error(
    #             message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    #
    #         # #  Retrieve messages error message
    #         # messages=[next(iter(error)) for error in serializer.errors.values()],
    #
    #     serializer.save()
    #     return Response(data={'store': serializer.data, 'status': status.HTTP_201_CREATED})
    #
    # @extend_schema(
    #     methods=['PUT'],
    #     summary="Update store information",
    #     parameters=[OpenApiParameter(
    #             name='shop_no', type=int, location=OpenApiParameter.PATH, required=True)],
    #     description="You can update shopping mall information.")
    # def update(self, request, shop_no):
    #     try:
    #         stores = self.get_queryset().get(no=shop_no)
    #     except Exception as ex:
    #         print('Error update store:', ex)
    #         return base_response_error(message='shop not found', status=status.HTTP_404_NOT_FOUND)
    #     serializer = self.get_serializer(stores, data=request.data, partial=True)
    #     if serializer.is_valid():
    #         serializer.save()
    #         return Response(data={'store': serializer.data, 'status': status.HTTP_200_OK})
    #     return base_response_error(
    #         message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    #
    # @extend_schema(
    #     methods=['DELETE'],
    #     summary="Delete store",
    #     parameters=[OpenApiParameter(
    #         name='shop_no', type=int, location=OpenApiParameter.PATH, required=True)],
    #     description="You can delete the shopping mall.")
    # def destroy(self, request, shop_no):
    #     try:
    #         instance = self.get_queryset().get(no=shop_no)
    #     except Exception as ex:
    #         print('Error delete store:', ex)
    #         return base_response_error(message='shop not found', status=status.HTTP_404_NOT_FOUND)
    #     instance.delete()
    #     return Response({'store': {'shop_no': shop_no}, 'status': status.HTTP_204_NO_CONTENT})


