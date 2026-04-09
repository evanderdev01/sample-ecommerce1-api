from django.db.models import Subquery, OuterRef, IntegerField
from django.db.models.functions import Cast
from rest_framework import status, serializers
from rest_framework.viewsets import GenericViewSet
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer

from customers.models import CustomerConsultation
# from products.models.products_variants_models import ErpComplexOption
# from products.models.products_options_models import ProductOptionSet, ProductOptionItem
from orders.models.orders_models import Order, OrderProduct, OrderPayment, OrderProductLog
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements

from orders.serializers.orders_items_serializers import (
    OrderItemSerializer, OrderItemCreateSerializer, OrderItemUpdateSerializer, OrderItemsQueryParamsSerializer,
)
from products.models.products_filed_models import ProductFiled
from products.models.products_models import Product, ProductGift
from shipping.models import DeliveryUrl, ProductDeliverySet
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Orders items'])
class OrderItemViewSet(GenericViewSet):
    queryset = OrderProduct.objects.all()
    serializer_class = OrderItemSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
        "POST": [["write_order"]],
        "PUT": [["write_order"]],
        "DELETE": [["write_order"]],
    }
    lookup_field = 'order_item_code'

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderItemCreateSerializer
        elif self.action == 'update':
            return OrderItemUpdateSerializer
        return OrderItemSerializer

    @extend_schema(
        operation_id="list_order_items",
        methods=['GET'],
        summary="Retrieve a list of order items",
        description="""You can look up all of the items in the order.
You can check the item owner code, product number, and your own item code.""",
        parameters=[
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve orders with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve order items using fields parameter',
                                                value='item_no,order_item_code,product_no'),
                                 OpenApiExample(name='Example 2: Retrieve a list of order items',
                                                value='')]),
            OpenApiParameter(name='order_id', type=str, location=OpenApiParameter.PATH, required=True),
        ],
        request=OrderItemsQueryParamsSerializer,
        responses={200: inline_serializer(
            name='OrderItemsResponseSerializer', fields={'items': OrderItemSerializer(many=True)})})
    def list_items(self, request, order_id):
        order_instance = Order.objects.filter(ono=order_id).exists()

        if not order_instance:
            return base_response_error(
                message='[order_id] is not found (parameter.order_id)', status=status.HTTP_404_NOT_FOUND)

        params = request.query_params
        params_serializer = OrderItemsQueryParamsSerializer(data=params)
        if not params_serializer.is_valid():
            errors = list(params_serializer.errors.values())[0][0]
            return base_response_error(
                message=errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        fields = params_serializer.validated_data.get('fields', [])

        order_items = OrderProduct.objects.only('no', 'ono', 'pno', 'complex_no').filter(ono=order_id).values(
            'no', 'pno', 'complex_no', 'dlv_no')

        products = [item['pno'] for item in order_items]
        order_products_no = [item['no'] for item in order_items]
        erp_complex = [item['complex_no'] for item in order_items]
        dlv_nos = [item['dlv_no'] for item in order_items]

        products_mapping = Product.objects.filter(no__in=products).values()
        delivery_set_nos = [item['delivery_set'] for item in products_mapping]

        products_mapping = {product['no']: product for product in products_mapping}

        order_payment_mapping = OrderPayment.objects.filter(
            ono=order_id, stat__in=[1, 2], type=1).values(
            'no', 'ono', 'bank', 'bank_account', 'bank_name', 'reason').first()

        # variants = ErpComplexOption.objects.filter(complex_no__in=erp_complex).values('complex_no', 'barcode')
        # variants_mapping = {variant['complex_no']: variant['barcode'] for variant in variants}

        product_gifts = ProductGift.objects.filter(complex_no__in=erp_complex).values('complex_no', 'attach_items')
        product_gifts_mapping = {gift['complex_no']: gift['attach_items'] for gift in product_gifts}

        delivery = DeliveryUrl.objects.filter(no__in=dlv_nos).values('no', 'name')
        delivery_mapping = {dlv['no']: dlv['name'] for dlv in delivery}

        product_filed = ProductFiled.objects.filter(pno__in=products).values('pno', 'fno', 'value')
        product_filed_mapping = {(filed['pno'], filed['fno']): filed['value'] for filed in product_filed}

        product_delivery = ProductDeliverySet.objects.filter(
            no__in=delivery_set_nos).values('no', 'delivery_type', 'delivery_loop_type')
        product_delivery_mapping = {delivery['no']: delivery for delivery in product_delivery}

        order_product_log_sub_queries = {
            'RETURN_COLLECTING': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='RETURN_COLLECTING'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'RETURN_REQUEST': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='RETURN_REQUEST'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'RETURN_DONE': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='RETURN_DONE'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'CANCEL_REQUEST': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='CANCEL_REQUEST'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'EXCHANGE_REQUEST': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='EXCHANGE_REQUEST'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'EXCHANGE_DONE': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='EXCHANGE_DONE'
                ).order_by('-no').values('reg_date')[:1]
            ),
        }

        order_product_log = OrderProductLog.objects.filter(opno__in=order_products_no).annotate(
            order_product_no=Cast('opno', IntegerField()),
            latest_return_collecting=order_product_log_sub_queries['RETURN_COLLECTING'],
            latest_return_request=order_product_log_sub_queries['RETURN_REQUEST'],
            latest_return_done=order_product_log_sub_queries['RETURN_DONE'],
            latest_cancel_request=order_product_log_sub_queries['CANCEL_REQUEST'],
            latest_exchange_request=order_product_log_sub_queries['EXCHANGE_REQUEST'],
            latest_exchange_done=order_product_log_sub_queries['EXCHANGE_DONE'],
        ).values('order_product_no', 'latest_return_collecting', 'latest_return_request', 'latest_return_done',
                 'latest_cancel_request', 'latest_exchange_request', 'latest_exchange_done')

        order_product_log_mapping = {log['order_product_no']: log for log in order_product_log}

        # product_option_mapping = {}
        # product_option_set_mapping = {}
        # last_option_name_tracker = {}

        # product_option_set = ProductOptionSet.objects.filter(pno__in=products).values('no', 'pno', 'name')
        # product_option_item = ProductOptionItem.objects.filter(pno__in=products).values('pno', 'no', 'opno', 'iname')

        customer_consultation_mapping = CustomerConsultation.objects.filter(
            ono=order_id).values('ono', 'content').first()

        order_items = self.get_queryset().filter(ono=order_id)

        serializer = self.get_serializer(
            order_items, many=True, fields=fields,
            context={
                'products_mapping': products_mapping,
                # 'variants_mapping': variants_mapping,
                'product_gifts_mapping': product_gifts_mapping,
                'product_filed_mapping': product_filed_mapping,
                'delivery_mapping': delivery_mapping,
                'order_payment_mapping': order_payment_mapping if order_payment_mapping else {},
                'customer_consultation_mapping': customer_consultation_mapping if customer_consultation_mapping else {},
                'product_delivery_mapping': product_delivery_mapping,
                'order_product_log_mapping': order_product_log_mapping,
                # 'product_option_mapping': product_option_mapping,
            })

        return Response(data={'items': serializer.data})

    @extend_schema(methods=['PUT'], summary="Update an order item",
                   operation_id='update_an_order_item',
                   description="""You can modify the order status for one item of the order.
You can change the status to Cancel/Exchange/Return and enter a reason.""",
                   parameters=[
                       OpenApiParameter(name="order_id", type=str, location=OpenApiParameter.PATH),
                       OpenApiParameter(name="order_item_code", type=str, location=OpenApiParameter.PATH),
                   ],
                   request=inline_serializer(
                       name="OrderItemUpdateRequestSerializer",
                       fields={
                           "shop_no": serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                           "request": OrderItemUpdateSerializer(),
                       }),
                   examples=[
                       OpenApiExample(
                           name='Update an order item',
                           value={
                               "shop_no": 1,
                               "request": {
                                   "claim_type": "C",
                                   "claim_status": "T",
                                   "claim_reason_type": None,
                                   "claim_reason": "Damaged product",
                                   "claim_quantity": 1,
                                   "multi_invoice": None
                               }
                           },
                           request_only=True,
                       ),
                       OpenApiExample(
                           name='Update an order item response',
                           value={
                               "item": {
                                   "shop_no": 1,
                                   "order_id": "20190613-0000027",
                                   "order_item_code": "20190613-0000027-01",
                                   "claim_type": "C",
                                   "claim_status": "T",
                                   "claim_reason_type": None,
                                   "claim_reason": "Damaged product",
                                   "claim_quantity": 1,
                                   "multi_invoice": None
                               }
                           },
                           response_only=True,
                       ),
                   ],
                   responses={200: inline_serializer(
                       name='OrderItemResponseSerializer', fields={'item': OrderItemSerializer()})})
    def update(self, request, order_id, order_item_code):
        request_data = request.data.get('request')
        if not request_data:
            return base_response_error(
                message="Invalid request format.", status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        order_instance = Order.objects.filter(ono=order_id).exists()

        if not order_instance:
            return base_response_error(
                message='[order_id] is not found (parameter.order_id)',
                status=status.HTTP_404_NOT_FOUND)

        # parsing order_item_code
        try:
            order_number, order_product_no = order_item_code.rsplit('-', 1)
            order_product_no = int(order_product_no)
        except:
            return base_response_error(
                message='[order_item_code] is invalid format. (parameter.order_item_code)',
                status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        # OrderProduct.no validation
        try:
            order_product = OrderProduct.objects.get(no=order_product_no, ono=order_id)
        except OrderProduct.DoesNotExist:
            return base_response_error(
                message='[order_item_code] is not found (parameter.order_item_code)',
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = OrderItemUpdateSerializer(order_product, data=request_data)
        if serializer.is_valid():
            serializer.save()
            response_data = {
                "item": serializer.data
            }
            return Response(response_data)
        else:
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
