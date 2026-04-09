from rest_framework import status, serializers
from rest_framework.viewsets import GenericViewSet, mixins
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer, OpenApiExample

from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements

from orders.models.orders_memos_models import OrderMemo
from orders.models.orders_models import Order
from orders.pagination import OrderMemoPaginator
from orders.serializers.orders_memo_serializers import OrderMemoSerializer, OrderMemoListAdminQueryParamsSerializer, \
    OrderMemoListQueryParamsSerializer, OrderMemoCreateUpdateSerializer

from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Orders memos'])
class OrderMemoViewSet(GenericViewSet):
    queryset = OrderMemo.objects.all()
    serializer_class = OrderMemoSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
        "DELETE": [["write_order"]],
    }
    lookup_field = 'memo_no'

    def get_serializer_class(self):
        if self.action in ('create', 'update'):
            return OrderMemoCreateUpdateSerializer

        return super().get_serializer_class()

    @extend_schema(
        operation_id="retrieve_list_admin_memo_for_an_order",
        methods=['GET'],
        summary="Retrieve a list of admin memos for an order",
        description="You can look up notes for multiple orders as a list.",
        parameters=[
            OpenApiParameter(name='limit', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Set the maximum number of search result.'),
            OpenApiParameter(name='offset', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Start location of list.'),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve memos with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve memos using fields parameter',
                                                value='memo_no,order_id,author_id'),
                                 OpenApiExample(name='Example 2: Retrieve a list of admin memos',
                                                value='')]),
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.QUERY, required=False),
        ],
        responses={200: inline_serializer(
            name='OrderMemoListAdminResponseSerializer', fields={'memos': OrderMemoSerializer(many=True)})},
    )
    def list_admin_memos(self, request):
        params = request.query_params
        request_serializer = OrderMemoListAdminQueryParamsSerializer(data=params)

        if not request_serializer.is_valid():
            return base_response_error(
                message=list(request_serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        order_id = request_serializer.validated_data.get('order_id', None)
        fields = request_serializer.validated_data.get('fields', None)

        if order_id:
            order_memos = self.get_queryset().filter(type="1", ono__in=order_id)
        else:
            order_memos = self.get_queryset().filter(type="1")
        paginator = OrderMemoPaginator()

        order_memos = paginator.paginate_queryset(order_memos, request)

        serializer = self.get_serializer(order_memos, many=True, fields=fields)

        return Response(data={'memos': serializer.data})

    @extend_schema(
        operation_id="retrieve_a_list_of_order_memos",
        methods=['GET'],
        summary="Retrieve a list of order memos",
        description="You can look up your order note.",
        parameters=[
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve memos with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve memos using fields parameter',
                                                value='memo_no,order_id,author_id'),
                                 OpenApiExample(name='Example 2: Retrieve a list of order memos',
                                                value='')]),
        ],
        responses={200: inline_serializer(
            name='OrderMemosResponseSerializer', fields={'memos': OrderMemoSerializer(many=True)})},
    )
    def list_memos(self, request, order_id):
        params = request.query_params
        request_serializer = OrderMemoListQueryParamsSerializer(data=params)

        if not request_serializer.is_valid():
            return base_response_error(
                message=list(request_serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        fields = request_serializer.validated_data.get('fields', None)

        order_memos = self.get_queryset().filter(type="1", ono=order_id)

        serializer = OrderMemoSerializer(order_memos, many=True, fields=fields)

        return Response(data={'memos': serializer.data})

    @extend_schema(methods=['POST'], summary="Create an order memo",
                   operation_id='create_an_order_memo',
                   description="You can create an order memo.",
                   parameters=[
                       OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
                   ],
                   request=inline_serializer(
                       name='OrderMemoCreateRequestSerializer', fields={
                           'shop_no': serializers.IntegerField(default=1, help_text='Shop number'),
                           'request': OrderMemoSerializer()
                       }),
                   responses={200: inline_serializer(name='OrderMemoResponseSerializer',
                                                     fields={'memo': OrderMemoSerializer()})})
    def create(self, request, order_id):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if not Order.objects.filter(ono=order_id).exists():
            return base_response_error(message='Order not found', status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(data=data)
        if not serializer.is_valid():
            errors = list(serializer.errors.values())[0][0]
            return base_response_error(
                message=errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        serializer.validated_data['ono'] = order_id
        serializer.save()

        return Response({'memo': serializer.data})

    @extend_schema(methods=['PUT'], summary="Update an order memo",
                   operation_id='update_an_order_memo',
                   description="You can update an order memo.",
                   parameters=[OpenApiParameter(name="order_id", type=str, location=OpenApiParameter.PATH),
                               OpenApiParameter(name='memo_no', type=str, location=OpenApiParameter.PATH)],
                   examples=[
                      OpenApiExample(
                        request_only=True,
                        name='Update an order memo',
                        value={
                            'shop_no': 1,
                            'request': {
                                "author_id": "string",
                                "content": "string",
                                "starred_memo": "Y",
                                "fixed": "Y"
                            }
                        }),
                   ],
                   responses={200: inline_serializer(name='OrderMemoResponseAfterSaveSerializer',
                                                     fields={'memo': OrderMemoSerializer()})})
    def update(self, request, order_id, memo_no):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            order_instance = self.get_queryset().get(no=memo_no, ono=order_id)
        except Exception as ex:
            print('Error update order:', ex)
            return base_response_error(message='Order memo not found', status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(order_instance, data=data, partial=True)

        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        serializer.save()

        return Response({'memo': serializer.data})

    @extend_schema(methods=['DELETE'], summary="Delete an order memo",
                   operation_id='delete_an_order_memo',
                   parameters=[OpenApiParameter(name="order_id", type=str, location=OpenApiParameter.PATH),
                               OpenApiParameter(name='memo_no', type=str, location=OpenApiParameter.PATH)],
                   responses={200: inline_serializer(
                       name='MemoDeleteDataResponseSerializer',
                       fields={'memo': inline_serializer(
                            name='MemoDeleteResponseSerializer',
                            fields={
                                'shop_no': serializers.IntegerField(default=1, required=False),
                                'memo_no': serializers.IntegerField(default=13)}
                       )})}

                   )
    def destroy(self, request, order_id, memo_no):
        try:
            instance = self.get_queryset().get(no=memo_no, ono=order_id)
        except Exception as ex:
            print('Error delete order memo:', ex)
            return base_response_error(message='Order memo not found', status=status.HTTP_404_NOT_FOUND)
        instance.delete()
        return Response({'memo': {'shop_no': 1, 'memo_no': int(memo_no)}})
