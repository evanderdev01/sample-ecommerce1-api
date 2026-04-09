from django.db.models import Q, OuterRef, Subquery
from django.db.models.functions import Coalesce
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, mixins, serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.decorators import action as decorator_action

from benefits.models.coupons_models import Coupon, CouponLog
from benefits.pagination import CouponPaginator
from benefits.serializers.coupons_serializers import CouponSerializer, CouponListRequestSerializer, \
    CouponCountRequestSerializer, CouponCreateSerializer
from benefits.utils.utils import benefits_field_mapping, benefits_additional_field_mapping
from customers.models import MemberGroup
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Coupons'])
class CouponViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = Coupon.objects.all()
    serializer_class = CouponSerializer
    pagination_class = CouponPaginator
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_promotion"]],
        "POST": [["write_promotion"]],
        "PUT": [["write_promotion"]],
        "DELETE": [["write_promotion"]],
    }

    def get_serializer_class(self):
        if self.action == 'create':
            return CouponCreateSerializer
        return super().get_serializer_class()

    lookup_field = 'coupon_no'

    @extend_schema(
        operation_id="list_coupons",
        methods=['GET'],
        summary="Retrieve a list of coupons",
        description="""Check the list of coupons created in the shopping mall. \n
You can check the coupon number, benefit classification, and coverage.""",
        parameters=[
            OpenApiParameter(name='coupon_no', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve a specific coupons with coupon_no parameter',
                             examples=[
                                 OpenApiExample(
                                     name='Retrieve a list of coupons',
                                     value='',
                                     request_only=True
                                 ),
                                 OpenApiExample(
                                     name='Retrieve a specific coupons with coupon_no parameter',
                                     value='6067023132200000081',
                                     request_only=True
                                 ),
                             ]),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve coupons with fields parameter.',
                             examples=[
                                 OpenApiExample(
                                     name='Retrieve a list of coupons',
                                     value='',
                                     request_only=True
                                 ),
                                 OpenApiExample(
                                     name='Retrieve coupons with fields parameter.',
                                     value='coupon_no,coupon_type,deleted',
                                     request_only=True),
                             ]),
        ],

        responses={200: CouponSerializer})
    def list(self, request):
        query_params = request.query_params
        request_serializer = CouponListRequestSerializer(data=query_params)

        request_serializer.is_valid(raise_exception=True)

        fields = request_serializer.validated_data.get('fields', None)
        coupon_no = request_serializer.validated_data.get('coupon_no', None)
        coupon_name = request_serializer.validated_data.get('coupon_name', None)

        coupons = self.get_queryset()

        filters = Q()

        if coupon_no:
            filters &= Q(no=coupon_no)

        if coupon_name:
            filters &= Q(name=coupon_name)

        # if fields:
        #     model_fields = list(set(val for field in fields if field in benefits_field_mapping
        #                             for val in benefits_field_mapping[field]))
        #
        #     coupons = coupons.only(*model_fields).filter(filters)
        #
        # else:
        coupons = coupons.filter(filters)

        paginator = self.pagination_class()

        coupons = paginator.paginate_queryset(coupons, request)

        coupons_nos = [coupon.no for coupon in coupons]

        latest_coupon_logs = CouponLog.objects.filter(cno=OuterRef('cno')).order_by('-reg_date')

        latest_coupon_logs = CouponLog.objects.annotate(
            latest_timestamp=Subquery(latest_coupon_logs.values('reg_date')[:1])
        ).filter(reg_date=Coalesce('latest_timestamp', 0), cno__in=coupons_nos)

        latest_coupon_logs = latest_coupon_logs.values_list('cno', 'stat')

        latest_coupon_logs_mapping = {log[0]: log[1] for log in latest_coupon_logs}

        serializer = self.get_serializer(
            coupons, many=True, fields=fields,
            context={
                'latest_coupon_logs_mapping': latest_coupon_logs_mapping
            })

        return Response(data={'coupons': serializer.data})

    @extend_schema(methods=['GET'], summary="Retrieve a count of coupons",
                   description="Look up the number of coupons created in the shopping mall.",
                   # parameters=[
                   # ],
                   responses={200: inline_serializer(
                       name='CouponCountSerializer',
                       fields={'count': serializers.IntegerField(read_only=True, default=24)})})
    @decorator_action(detail=False, methods=['get'], url_path='count')
    def count(self, request):
        params = request.query_params
        params_serializer = CouponCountRequestSerializer(data=params)
        params_serializer.is_valid(raise_exception=True)

        queryset = self.get_queryset()

        return Response({'count': queryset.count(), 'status': status.HTTP_200_OK})

    @extend_schema(methods=['POST'], summary="Create a coupon",
                   description="""You can issue coupons for shopping malls. \n
You can issue it by specifying the coupon name, benefit classification, and coverage.""",
                   examples=[
                       OpenApiExample(name='Create a coupon using only required fields',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "coupon_name": "Special Discount Coupon",
                                              "benefit_type": "B",
                                              "issue_type": "M",
                                              "available_period_type": "M",
                                              "available_site": [
                                                  "W",
                                                  "M"
                                              ],
                                              "available_scope": "O",
                                              "available_product": "U",
                                              "available_category": "U",
                                              "available_amount_type": "E",
                                              "available_coupon_count_by_order": 1
                                          }}),
                       OpenApiExample(name='Create a coupon',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "coupon_name": "Special Discount Coupon",
                                              "benefit_type": "A",
                                              "issue_type": "M",
                                              "available_period_type": "F",
                                              "available_begin_datetime": "2019-04-10",
                                              "available_end_datetime": "2019-04-13",
                                              "available_site": [
                                                  "W",
                                                  "M"
                                              ],
                                              "available_scope": "O",
                                              "available_product": "I",
                                              "available_product_list": [
                                                  1,
                                                  2
                                              ],
                                              "available_category": "I",
                                              "available_category_list": [
                                                  1,
                                                  2
                                              ],
                                              "available_amount_type": "E",
                                              "available_coupon_count_by_order": 1,
                                              "available_price_type": "O",
                                              "available_order_price_type": "U",
                                              "available_min_price": "1.00",
                                              "discount_amount": {
                                                  "benefit_price": "3.00"
                                              }}})
                   ],
                   responses={200: inline_serializer(
                       name='CouponCreateResponseSerializer', fields={'coupon': CouponSerializer()})})
    def create(self, request):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        serializer = self.get_serializer(data=data)

        if not serializer.is_valid():
            error = list(serializer.errors.values())[0]

            if isinstance(error, dict):
                error = list(error.values())[0]

            return base_response_error(
                message=error[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        retrieve_instance = serializer.save()

        response_serializer = CouponSerializer(
            retrieve_instance, context={'latest_coupon_logs_mapping': {}})

        return Response({'coupon': response_serializer.data})
