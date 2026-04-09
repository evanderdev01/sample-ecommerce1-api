import datetime

from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import action as decorator_action
from rest_framework.viewsets import GenericViewSet, mixins
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer

from orders.models.orders_models import Order, OrderProduct
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements

from orders.pagination import OrderPaginator
from orders.serializers.order_products_add_serializers import AddOrderProductSerializer
from orders.serializers.orders_serializers import (
    OrderSerializer, ListOrdersQueryParamsSerializer, RetrieveOrderParamsSerializer, CountOrderResponseSerializer,
    CountOrdersQueryParamsSerializer, OrderDetailSerializer, OrderBulkUpdateSerializer,
    OrderRetrieveUpdateSerializer, OrderUpdateSerializer
)
# from orders.utils.constant import CONST_CLAIM_STATUS
from orders.utils.utils import order_embed_fields, orders_mapping_fields
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Orders'])
class OrderViewSet(mixins.RetrieveModelMixin, GenericViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    # pagination_class = OrderPaginator
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
        "DELETE": [["write_order"]],
    }
    lookup_field = 'order_id'

    def get_serializer_class(self):
        if self.action == 'update':
            return OrderUpdateSerializer
        if self.action == 'retrieve':
            return OrderDetailSerializer
        if self.action == 'add_order_products':
            return AddOrderProductSerializer
        return super().get_serializer_class()

    @extend_schema(
        operation_id="list_orders",
        methods=['GET'],
        summary="Retrieve a list of orders",
        description="""You can look up your order as a list.

You can check the order number, currency unit, member ID, etc.

Sub-resources can be used as embedded to retrieve more information needed for a single call.""",
        parameters=[
            OpenApiParameter(name='limit', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Set the maximum number of search result.'),
            OpenApiParameter(name='offset', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Start location of list.'),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve orders with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve orders using fields parameter',
                                                value='order_id,initial_order_amount,actual_order_amount'),
                                 OpenApiExample(name='Example 2: Retrieve a list of orders',
                                                value='')]),
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Order ID',
                             examples=[
                                 OpenApiExample(
                                     name='Example 1: Retrieve specific order by order_id.',
                                     value='20230904-F2713'),
                                 OpenApiExample(
                                     name='Example 2: Retrieve a list of orders.',
                                     value='')]),
            OpenApiParameter(
                name='start_date', type=datetime.date, location=OpenApiParameter.QUERY, required=True,
                description='Search Start Date. Format YYYY-MM-DD'),
            OpenApiParameter(
                name='end_date', type=datetime.date, location=OpenApiParameter.QUERY, required=True,
                description='Search End Date. Format YYYY-MM-DD'),
            OpenApiParameter(
                name='date_type', type=str, location=OpenApiParameter.QUERY, required=False,
                description='''Date type

Date filter type for search. The default value is date of order.'''),
            OpenApiParameter(
                name='order_status', type=str, location=OpenApiParameter.QUERY, required=False,
                description='''Order status

Order status. Each status has its own code

You can search multiple item with ,(comma)'''),
            OpenApiParameter(
                name='payment_method', type=str, location=OpenApiParameter.QUERY, required=False,
                description='Payment method'),

        ],
        responses={200: inline_serializer(
            name='OrderListResponseSerializer', fields={'orders': OrderSerializer(many=True)})})
    def list_orders(self, request):
        params = request.query_params
        params_serializer = ListOrdersQueryParamsSerializer(data=params)
        if not params_serializer.is_valid():
            errors = list(params_serializer.errors.values())[0]
            if isinstance(errors, dict):
                errors = errors[list(errors.keys())[0]]
            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        fields = params_serializer.validated_data.get('fields', [])
        order_id = params_serializer.validated_data.get('order_id', None)

        start_date = params_serializer.validated_data.get('start_date')
        end_date = params_serializer.validated_data.get('end_date')
        order_status = params_serializer.validated_data.get('order_status', None)
        payment_method = params_serializer.validated_data.get('payment_method', None)
        member_type = params_serializer.validated_data.get('member_type', None)
        date_type = params_serializer.validated_data.get('date_type', 'date1')

        filters = Q(**{f"{date_type}__range": [start_date, end_date]})

        if order_status:
            filters &= Q(status__in=order_status)

        if order_id:
            filters &= Q(ono__in=order_id)

        if payment_method:
            filters &= Q(pay_type__in=payment_method)

        if member_type:
            pass

        if fields:
            model_fields = list(set(val for field in fields if field in orders_mapping_fields
                                    for val in orders_mapping_fields[field]))
            orders = self.get_queryset().only(*model_fields).filter(filters).order_by(f'{date_type}')
        else:
            orders = self.get_queryset().filter(filters).order_by(f'{date_type}')

        paginator = OrderPaginator()

        paginate_queryset = paginator.paginate_queryset(orders, request)

        serializer = self.get_serializer(paginate_queryset, many=True, fields=fields)

        return Response(data={'orders': serializer.data}, status=status.HTTP_200_OK)

    @extend_schema(
        operation_id='retrieve_order',
        methods=['GET'],
        summary="Retrieve an order",
        description="""You can inquire about 1 order.
You can check the order number, member ID, payment method, etc.
Sub-resources can be used as embedded to retrieve more information needed for a single call.""",
        parameters=[
            OpenApiParameter(name="order_id", type=str, location=OpenApiParameter.PATH),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve an order with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve an order using fields parameter',
                                                value='order_id,x_order_id,buyer_name,products,order_memo'),
                                 OpenApiExample(name='Example 2: Retrieve an order',
                                                value='')]),
            OpenApiParameter(name='embed', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve an order with embed.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve an order with embed',
                                                value='items,receivers,buyer'),
                                 OpenApiExample(name='Example 2: Retrieve an order',
                                                value='')]),
        ],
        responses={200: inline_serializer(
            name='OrderRetrieveResponseSerializer', fields={'order': OrderDetailSerializer()})}
    )
    def retrieve(self, request, order_id):
        try:
            params = request.query_params
            params_serializer = RetrieveOrderParamsSerializer(data=params)

            if not params_serializer.is_valid():
                return base_response_error(
                    message=list(params_serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            fields = params_serializer.validated_data.get('fields', [])
            embed = params_serializer.validated_data.get('embed', [])

            embed = [field.replace('return', 'returns') if field == 'return' else field for field in embed]
            embed = [field for field in embed if field in order_embed_fields]

            if fields:
                model_fields = list(set(val for field in fields if field in orders_mapping_fields
                                        for val in orders_mapping_fields[field]))

                queryset = self.get_queryset().only(*model_fields).get(ono=order_id)
            else:
                queryset = self.get_queryset().get(ono=order_id)

            order_items = OrderProduct.objects.filter(ono=order_id)

            serializer = self.get_serializer(
                queryset, fields=fields, embed=embed, context={'order_items': order_items})
            response_data = serializer.data

        except Exception as ex:
            print(ex)
            return base_response_error(message='order not found', status=status.HTTP_404_NOT_FOUND)

        return Response({'order': response_data, 'status': status.HTTP_200_OK})

    @extend_schema(methods=['GET'], summary="Retrieve a count of orders",
                   operation_id='count_orders',
                   description="You can retrieve the number of orders.",
                   parameters=[
                       OpenApiParameter(
                           name='start_date', type=datetime.date, location=OpenApiParameter.QUERY, required=False,
                           description='Search Start Date. Format YYYY-MM-DD'),
                       OpenApiParameter(
                           name='end_date', type=datetime.date, location=OpenApiParameter.QUERY, required=False,
                           description='Search End Date. Format YYYY-MM-DD'),
                       OpenApiParameter(
                           name='order_id', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='Specific order ID'),
                       OpenApiParameter(
                           name='order_status', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='''Order status

Order status. Each status has its own code

You can search multiple item with ,(comma)'''),
                       OpenApiParameter(
                           name='payment_method', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='Payment method'),

                   ],
                   responses={200: CountOrderResponseSerializer})
    @decorator_action(detail=False, methods=['get'], url_path='count')
    def count(self, request):
        params = request.query_params
        params_serializer = CountOrdersQueryParamsSerializer(data=params)

        if not params_serializer.is_valid():
            errors = list(params_serializer.errors.values())[0]
            if isinstance(errors, dict):
                errors = errors[list(errors.keys())[0]]
            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        filters = Q()

        start_date = params_serializer.validated_data.get('start_date', None)
        end_date = params_serializer.validated_data.get('end_date', None)
        order_id = params_serializer.validated_data.get('order_id', None)
        order_status = params_serializer.validated_data.get('order_status', None)
        payment_method = params_serializer.validated_data.get('payment_method', None)
        member_type = params_serializer.validated_data.get('member_type', None)

        if start_date is not None and end_date is not None:
            filters &= Q(date1__range=[start_date, end_date])

        if order_status:
            filters &= Q(status__in=order_status)

        if order_id:
            filters &= Q(ono=order_id)

        if payment_method:
            filters &= Q(pay_type__in=payment_method)

        if member_type:
            pass

        queryset = self.get_queryset().filter(filters)

        return Response({'count': queryset.count(), 'status': status.HTTP_200_OK})

    # @extend_schema(
    #     methods=['POST'], summary='Add order products',
    #     operation_id='add_order_products',
    #     description="Add more order products to existing order or exchange order", )
    # @decorator_action(detail=False, methods=['POST'], url_path='add-order-products', name='add_order_products')
    # def add_order_products(self, request):
    #     data = request.data
    #     try:
    #
    #         serializers = self.get_serializer(data=data)
    #
    #         if not serializers.is_valid():
    #             errors = list(serializers.errors.values())[0]
    #             if isinstance(errors[0], dict):
    #                 for index, error_dict in enumerate(errors):
    #                     if error_dict:
    #                         _, first_message = next(iter(error_dict.items()))
    #                         formatted_message = first_message[0].replace("products", f"products[{index}]")
    #                         return base_response_error(
    #                             message=formatted_message, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    #
    #             return base_response_error(
    #                 message=list(serializers.errors.values())[0][0],
    #                 status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    #
    #         order_id = serializers.save()
    #
    #         instance = self.get_queryset().get(ono=order_id)
    #
    #         response_serializer = OrderDetailSerializer(instance)
    #         response_serializer = response_serializer.data
    #
    #         return Response({'order': response_serializer})
    #
    #     except Exception as ex:
    #         print('Error add order:', ex)
    #         return base_response_error(
    #             message='order not found', status=status.HTTP_404_NOT_FOUND)

    # @extend_schema(methods=['POST'], summary="Create an order",
    #                operation_id='create_an_order',
    #                description="You can create an order.",
    #                # examples=[
    #                #     OpenApiExample(name='Example 1: Create an order using only required fields',
    #                #                    value='[{"order_id": "20171207-0000021", "process_status": "prepare", '
    #                #                          '"order_item_code": ["20171207-0000021-01", "20171207-0000021-02"]}, '
    #                #                          '{"order_id": "20171207-0000023", "process_status": "prepare", '
    #                #                          '"order_item_code": ["20171207-0000023-01", "20171207-0000023-02"]}]'),
    #                # ],
    #
    #                responses={200: OrderDetailSerializer})
    # def create(self, request):
    #     data = request.data
    #     serializer = OrderSerializer(data=data)
    #     if not serializer.is_valid():
    #         errors = list(serializer.errors.values())[0]
    #
    #         if isinstance(errors[0], dict):
    #             for index, error_dict in enumerate(errors):
    #                 if error_dict:
    #                     _, first_message = next(iter(error_dict.items()))
    #                     formatted_message = first_message[0].replace("products", f"products[{index}]")
    #                     return base_response_error(
    #                         message=formatted_message, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    #
    #         return base_response_error(
    #             message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    #     order_id = serializer.save()
    #     instance = self.get_queryset().get(ono=order_id)
    #
    #     response_serializer = OrderDetailSerializer(instance)
    #     response_serializer = response_serializer.data
    #
    #     return Response({'order': response_serializer})

    @extend_schema(methods=['PUT'], summary="Update an order status",
                   operation_id='update_an_order',
                   description="""You can modify the status of one order.
Please check the Order buyer and Order recipients to modify the buyer or recipient's information.
Please check the Orders shipments for the delivery of your order.""",
                   parameters=[OpenApiParameter(name="order_id", type=str, location=OpenApiParameter.PATH), ],
                   examples=[
                       OpenApiExample(name='Example 1: Update an order status',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "process_status": "prepare",
                                              "order_item_code": ["20180627-0000017-01", "20180627-0000017-02"]
                                          }}
                                      ),
                       OpenApiExample(name='Example 1: Update an order status response',
                                      response_only=True,
                                      value={
                                          "order": {
                                              "shop_no": 1,
                                              "process_status": "prepare",
                                              "order_item_code": [
                                                  "20180627-0000017-01",
                                                  "20180627-0000017-02"
                                              ],
                                              "purchase_confirmation": None,
                                              "collect_points": "F",
                                              "show_shipping_address": None
                                          }
                                      }
                                      ),
                   ],
                   request=OrderUpdateSerializer,
                   responses={200: inline_serializer(
                       name='OrderRetrieveUpdateResponseSerializer',
                       fields={'order': OrderRetrieveUpdateSerializer()})})
    def update(self, request, order_id):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        order_instance = Order.objects.filter(ono=order_id)

        if not order_instance.exists():
            return base_response_error(message='[order_id] is invalid. (parameter.order_id)',
                                       status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            self.get_queryset().filter(ono=order_id)
        except ObjectDoesNotExist:
            return base_response_error(message='[order_id] is invalid. (parameter.order_id)',
                                       status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        except Exception as ex:
            print('Error update order:', ex)
            return base_response_error(
                message='an error occur when trying to update an order', status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        serializer = self.get_serializer(
            data=data, context={'order_id': order_id})

        if not serializer.is_valid():
            error = list(serializer.errors.values())[0][0]
            if isinstance(error, list):
                error = error[0]
            return base_response_error(
                message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        validated_data = serializer.validated_data
        item_nos = validated_data.pop('order_item_code')
        order_status = validated_data.pop('status')
        order_items = OrderProduct.objects.filter(ono=order_id, no__in=item_nos).order_by('no')

        all_items = OrderProduct.objects.filter(ono=order_id).values_list('no', flat=True).distinct()

        exclude_items = OrderProduct.objects.filter(
            ono=order_id, status=order_status).exclude(no__in=item_nos).values_list('no', flat=True).distinct()

        all_items_updated_flag = set(all_items) == set(exclude_items) | set(item_nos)

        with transaction.atomic():
            if order_status == 'PAY_WAITING':
                if all_items_updated_flag:
                    order_instance.update(status=order_status, date1=timezone.now().timestamp())

                order_items.update(status=order_status, pay_status=order_status, date1=timezone.now())
            elif order_status == 'PAYED':
                if all_items_updated_flag:
                    order_instance.update(status=order_status, date2=timezone.now().timestamp())
                order_items.update(status=order_status, pay_status=order_status, date2=timezone.now())
            elif order_status == 'PLACE':
                if all_items_updated_flag:
                    order_instance.update(status=order_status, date3=timezone.now().timestamp())
                order_items.update(status=order_status, dlv_status=order_status, date3=timezone.now())
            elif order_status == 'PLACE_HOLD':
                if all_items_updated_flag:
                    order_instance.update(status=order_status)
                order_items.update(status=order_status, dlv_status=order_status)

        order_serializer = OrderRetrieveUpdateSerializer(
            order_items, many=True)

        data = order_serializer.data

        order_data = {
            "order_id": data[0]['order_id'],
            "process_status: ": data[0]['process_status'],
            "purchase_confirmation": data[0]['purchase_confirmation'],
            "collect_points": data[0]['collect_points'],
            "show_shipping_address": data[0]['show_shipping_address'],
            "order_item_code": [item['order_item_code'] for item in data]
        }

        return Response({'order': order_data})

    @extend_schema(methods=['PUT'], summary="Update status for multiple orders.",
                   operation_id='update_status_multiple_orders',
                   description="""You can modify the order status of multiple orders. \n
Please check the Order buyer and Order recipients to modify the buyer or recipient's information. \n
Please check the Orders shipments for the delivery of your order.""",
                   examples=[
                       OpenApiExample(name='Update status for multiple orders',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "requests": [
                                              {
                                                  "order_id": "20171207-0000021",
                                                  "process_status": "prepare",
                                                  "order_item_code": [
                                                      "20171207-0000021-01",
                                                      "20171207-0000021-02"
                                                  ]
                                              },
                                              {
                                                  "order_id": "20171207-0000023",
                                                  "process_status": "prepare",
                                                  "order_item_code": [
                                                      "20171207-0000023-01",
                                                      "20171207-0000023-02"]
                                              }]}
                                      ),
                       OpenApiExample(name='Update status for multiple orders response',
                                      response_only=True,
                                      value={
                                          "orders": [
                                              {
                                                  "shop_no": 1,
                                                  "order_id": "20171207-0000021",
                                                  "process_status": "prepare",
                                                  "order_item_code": [
                                                      "20171207-0000021-01",
                                                      "20171207-0000021-02"
                                                  ],
                                                  "purchase_confirmation": None,
                                                  "collect_points": "F",
                                                  "show_shipping_address": None
                                              },
                                              {
                                                  "shop_no": 1,
                                                  "order_id": "20171207-0000023",
                                                  "process_status": "prepare",
                                                  "order_item_code": [
                                                      "20171207-0000023-01",
                                                      "20171207-0000023-02"
                                                  ],
                                                  "purchase_confirmation": None,
                                                  "collect_points": "F",
                                                  "show_shipping_address": None
                                              }
                                          ]
                                      }
                                      )
                   ],
                   request=OrderBulkUpdateSerializer,
                   responses={200: OrderBulkUpdateSerializer()})
    def bulk_update(self, request):
        try:
            data = request.data['requests']

            if not isinstance(data, list) or not data:
                return base_response_error(
                    message='Request should be a list of items', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        serializer = OrderBulkUpdateSerializer(data=data, many=True)

        if not serializer.is_valid():
            for idx, error in enumerate(serializer.errors):
                if error:
                    if isinstance(error, dict):
                        error = list(error.values())[0][0]
                        if isinstance(error, list):
                            error = error[0].replace("parameter.", f"parameter[{idx}].")
                        else:
                            error = error.replace("parameter.", f"parameter[{idx}].")
                    return base_response_error(
                        message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        response_data = []

        for validated_data in serializer.validated_data:
            order_item_code = validated_data.pop('order_item_code')
            order_status = validated_data.pop('status')
            order_items = OrderProduct.objects.filter(no__in=order_item_code)
            order_instance = Order.objects.filter(ono=validated_data['ono'])

            all_items = OrderProduct.objects.filter(ono=validated_data['ono']).values_list('no', flat=True).distinct()

            exclude_items = OrderProduct.objects.filter(
                ono=validated_data['ono'], status=order_status).exclude(
                no__in=order_item_code).values_list('no', flat=True).distinct()

            all_items_updated_flag = set(all_items) == set(exclude_items) | set(order_item_code)

            with transaction.atomic():
                if order_status == 'PAY_WAITING':
                    order_items.update(status=order_status, pay_status=order_status, date1=timezone.now())
                    if all_items_updated_flag:
                        order_instance.update(status=order_status, date1=timezone.now().timestamp())

                elif order_status == 'PAYED':
                    order_items.update(status=order_status, pay_status=order_status, date2=timezone.now())
                    if all_items_updated_flag:
                        order_instance.update(status=order_status, date2=timezone.now().timestamp())

                elif order_status == 'PLACE':
                    order_items.update(status=order_status, dlv_status=order_status, date3=timezone.now())
                    if all_items_updated_flag:
                        order_instance.update(status=order_status, date3=timezone.now().timestamp())
                elif order_status == 'PLACE_HOLD':
                    order_items.update(status=order_status, dlv_status=order_status)
                    if all_items_updated_flag:
                        order_instance.update(status=order_status)

            order_item_serializer = OrderRetrieveUpdateSerializer(order_items, many=True)
            order_item_serializer = order_item_serializer.data
            order_data = {
                "order_id": order_item_serializer[0]['order_id'],
                "process_status: ": order_item_serializer[0]['process_status'],
                "purchase_confirmation": order_item_serializer[0]['purchase_confirmation'],
                "collect_points": order_item_serializer[0]['collect_points'],
                "show_shipping_address": order_item_serializer[0]['show_shipping_address'],
                "order_item_code": [item['order_item_code'] for item in order_item_serializer]
            }
            response_data.append(order_data)

        return Response({'orders': response_data})
