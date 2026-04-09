from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status, serializers
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.decorators import action as decorator_action

from benefits.models.benefits_models import Event
from benefits.pagination import BenefitPaginator
from benefits.serializers.benefits_serializers import (
    PromotionSerializer, PromotionListRequestSerializer, PromotionCustomerSerializer, PromotionRequestSerializer,
    PromotionCountRequestSerializer, PromotionCreateUpdateSerializer, PromotionDeleteSerializer
)
from benefits.utils.utils import benefits_field_mapping, benefits_additional_field_mapping
from customers.models import MemberGroup
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Benefits'])
class BenefitViewSet(ReadOnlyModelViewSet):
    queryset = Event.objects.all()
    serializer_class = PromotionSerializer
    pagination_class = BenefitPaginator
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_promotion"]],
        "POST": [["write_promotion"]],
        "PUT": [["write_promotion"]],
        "DELETE": [["write_promotion"]],
    }

    lookup_field = 'benefit_no'

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PromotionCustomerSerializer
        elif self.action in ('create', 'update'):
            return PromotionCreateUpdateSerializer
        return super().get_serializer_class()

    @extend_schema(
        operation_id="list_benefits",
        methods=['GET'],
        summary="Retrieve a list of customer benefits",
        description="""You can view the benefits as a list.

You can inquire about the progress of the benefits, the name of the benefits, and the type of benefits.

You can only view benefits that are currently in progress, or you can view benefits over a specific period of time.""",
        parameters=[
            OpenApiParameter(name='limit', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Set the maximum number of search result.'),
            OpenApiParameter(name='offset', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Start location of list.'),
            OpenApiParameter(name='benefit_name', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve a specific benefits with benefit_name parameter',
                             examples=[
                                 OpenApiExample(
                                     name='Retrieve a list of customer benefits',
                                     value='',
                                     request_only=True
                                 ),
                                 OpenApiExample(
                                     name='Retrieve a specific benefits with benefit_name parameter',
                                     value='강윤성 프로모션 기획전 테스트',
                                     request_only=True
                                 ),
                             ]),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve customer benefits with fields parameter.',
                             examples=[
                                 OpenApiExample(
                                     name='Retrieve a list of customer benefits',
                                     value='',
                                     request_only=True
                                 ),
                                 OpenApiExample(
                                     name='Retrieve customer benefits with fields parameter.',
                                     value='benefit_no,use_benefit,benefit_name',
                                     request_only=True),
                             ]),
        ],

        responses={200: PromotionSerializer})
    def list(self, request):
        query_params = request.query_params
        request_serializer = PromotionListRequestSerializer(data=query_params)

        request_serializer.is_valid(raise_exception=True)

        benefit_name = request_serializer.validated_data.get('benefit_name', None)
        platform_type = request_serializer.validated_data.get('platform_type', None)
        fields = request_serializer.validated_data.get('fields', None)

        benefits = self.get_queryset()

        filters = Q()

        if benefit_name:
            filters &= Q(event_name=benefit_name)

        if platform_type:
            # TODO filter benefits by promotion
            pass

        if fields:
            model_fields = list(set(val for field in fields if field in benefits_field_mapping
                                    for val in benefits_field_mapping[field]))

            benefits = benefits.only(*model_fields).filter(filters)

        else:
            benefits = benefits.filter(filters)

        paginator = self.pagination_class()

        benefits = paginator.paginate_queryset(benefits, request)

        customer_group_list = MemberGroup.objects.values_list('no', flat=True)

        serializer = self.get_serializer(benefits, many=True, fields=fields,
                                         context={'customer_group_list': customer_group_list})

        return Response(data={'benefits': serializer.data})

    @extend_schema(
        operation_id='retrieve_customer_benefit',
        methods=['GET'],
        summary="Retrieve a customer benefit",
        description="""You can view specific benefits in detail.

You can check detailed settings such as term discounts and member discounts that are not available in the list 
inquiry.""",
        parameters=[
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve a product category with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve a benefit with fields parameter',
                                                value='use_benefit,benefit_name,benefit_type,platform_types'),
                                 OpenApiExample(name='Example 2: Retrieve a customer benefit',
                                                value='')]),
            OpenApiParameter(name='benefit_no', type=int, location=OpenApiParameter.PATH)
        ],
        responses={200: inline_serializer(
            name='PromotionCustomerResponseSerializer', fields={'benefit': PromotionCustomerSerializer()})}
    )
    def retrieve(self, request, benefit_no):
        try:
            params = request.query_params
            params_serializer = PromotionRequestSerializer(data=params)
            params_serializer.is_valid(raise_exception=True)
            fields = params_serializer.validated_data.get('fields', None)
            if fields:
                model_fields = list(set(val for field in fields if field in benefits_additional_field_mapping
                                        for val in benefits_additional_field_mapping[field]))

                queryset = self.get_queryset().only(*model_fields).get(no=benefit_no)
            else:
                queryset = self.get_queryset().get(no=benefit_no)
        except Exception as ex:
            print(ex)
            return base_response_error(message='customer benefit not found', status=status.HTTP_404_NOT_FOUND)

        customer_group_list = MemberGroup.objects.values_list('no', flat=True)

        serializer = self.get_serializer(queryset, fields=fields,
                                         context={'customer_group_list': customer_group_list})
        return Response({'benefit': serializer.data})

    @extend_schema(methods=['GET'], summary="Retrieve a count of customer benefits",
                   description="""You can view the number of benefits. \n

You can only view benefits that are currently in progress, or you can view benefits over a specific period of time.""",
                   parameters=[
                       # OpenApiParameter(
                       #     name='shop_no', type=str, location=OpenApiParameter.QUERY, required=False,
                       #     description='A unique number assigned to a store using the default store language or '
                       #                 'other languages'),
                       #                        OpenApiParameter(
                       #                            name='use_benefit', type=str, location=OpenApiParameter.QUERY,
                       #                            required=False, description='''whether proceed benefit
                       # T : proceed
                       # F : do not proceed'''),
                       # OpenApiParameter(
                       #     name='benefit_name', type=str, location=OpenApiParameter.QUERY, required=False,
                       #     description='name of benefit'),
                       #                        OpenApiParameter(
                       #                            name='benefit_type', type=str, location=OpenApiParameter.QUERY,
                       #                            required=False, description="""detail type of benefit
                       #
                       # Type of benefit. Each type has different benefit."""),
                       #                        OpenApiParameter(
                       #                            name='period_type', type=str, location=OpenApiParameter.QUERY,
                       #                            required=False, description="""type of benefit period
                       #
                       # R : registered date of benefit
                       # S : start date of benefit
                       # E : end date of benefit"""),
                       OpenApiParameter(
                           name='benefit_start_date', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='Search Start Date'),
                       OpenApiParameter(
                           name='benefit_end_date', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='Search End Date'),
                       #                        OpenApiParameter(
                       #                            name='platform_types', type=str, location=OpenApiParameter.QUERY,
                       #                            required=False, description='''overage of benefit
                       #
                       # You can search multiple item with ,(comma)
                       #
                       # P : PC shopping mall
                       # M : Mobile shopping mall
                       # A : Plus app'''),

                   ],
                   responses=inline_serializer(
                       name='BenefitCountResponse',
                       fields={'count': serializers.IntegerField(required=False, default=3)}))
    @decorator_action(detail=False, methods=['get'], url_path='count')
    def count(self, request):
        params = request.query_params
        params_serializer = PromotionCountRequestSerializer(data=params)
        params_serializer.is_valid(raise_exception=True)

        # benefit_name = params_serializer.validated_data.get('benefit_name', None)
        # benefit_type = params_serializer.validated_data.get('benefit_type', None)
        # period_type = params_serializer.validated_data.get('period_type', None)
        benefit_start_date = params_serializer.validated_data.get('benefit_start_date', None)
        benefit_end_date = params_serializer.validated_data.get('benefit_end_date', None)
        # platform_types = params_serializer.validated_data.get('platform_types', None)

        filters = Q()

        # if benefit_name:
        #     filters |= Q(event_name=benefit_name)

        # if benefit_type:
        #     filters |= Q()

        # if period_type:
        #     filters |= Q()

        if benefit_start_date:
            filters &= Q(event_begin=benefit_start_date)

        if benefit_end_date:
            filters &= Q(event_finish=benefit_end_date)

        # if platform_types:
        #     filters |= Q()

        queryset = self.get_queryset().filter(filters)

        return Response({'count': queryset.count(), 'status': status.HTTP_200_OK})

    @extend_schema(methods=['POST'], summary="Create a customer benefit",
                   description="""You can create new benefits.

You can choose from discounts or gifts, and you can choose from benefits, discount periods, etc.""",
                   examples=[
                       OpenApiExample(name='Example 1: Create a promotion of period discount',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "use_benefit": "T", "benefit_name": "Sample Benefit",
                                              "benefit_division": "D", "benefit_type": "DP", "use_benefit_period": "T",
                                              "benefit_start_date": "2021-08-04T12:00:00",
                                              "benefit_end_date": "2021-08-11T12:00:00",
                                              "platform_types": ["P", "M"],
                                              "period_sale": {
                                                  "discount_value": "10.00", "discount_value_unit": "P",
                                                  "discount_truncation_unit": "T", "discount_truncation_method": "U"
                                              }
                                          }})
                   ],
                   responses={201: inline_serializer(
                       name='PromotionCustomerCreateResponseSerializer',
                       fields={'benefit': PromotionCustomerSerializer()})})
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

        customer_group_list = MemberGroup.objects.values_list('no', flat=True)

        response_serializer = PromotionCustomerSerializer(
            retrieve_instance, context={'customer_group_list': customer_group_list})

        return Response({'benefit': response_serializer.data}, status=status.HTTP_201_CREATED)

    @extend_schema(methods=['PUT'], summary="Update a customer benefit",
                   description="""You can modify certain benefits.

Except for discount types, you can modify details such as benefit duration, progress, and benefit name.""",
                   examples=[
                       OpenApiExample(name='Example 1: Update target participants of benefits to member only',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "use_benefit": "T",
                                              "benefit_name": "my benefit",
                                              "benefit_division": "D",
                                              "benefit_type": "DP",
                                              "use_benefit_period": "T",
                                              "benefit_start_date": "2021-08-04T12:00:00+0900",
                                              "benefit_end_date": "2021-08-11T12:00:00+0900",
                                              "platform_types": [
                                                  "P",
                                                  "M"
                                              ],
                                              "period_sale": {
                                                  "discount_value_unit": "P",
                                                  "discount_truncation_unit": "T"
                                              }

                                          }
                                      }),
                       OpenApiExample(name='Example 2: Update discount rates of the benefits to 15%',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "use_benefit": "T",
                                              "benefit_name": "my benefit",
                                              "benefit_division": "D",
                                              "benefit_type": "DP",
                                              "use_benefit_period": "T",
                                              "benefit_start_date": "2021-08-04T12:00:00+0900",
                                              "benefit_end_date": "2021-08-11T12:00:00+0900",
                                              "platform_types": [
                                                  "P",
                                                  "M"
                                              ],
                                              "period_sale": {
                                                  "discount_value": "15.00", "discount_value_unit": "P",
                                                  "discount_truncation_unit": "T", "discount_truncation_method": "U"
                                              }
                                          }
                                      }),
                   ],
                   parameters=[
                       OpenApiParameter(name='benefit_no', type=int, location=OpenApiParameter.PATH),
                   ],
                   responses={200: inline_serializer(
                       name='PromotionCustomerUpdateResponseSerializer',
                       fields={'benefit': PromotionCustomerSerializer()})})
    def update(self, request, benefit_no):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            promotion_instance = self.get_queryset().get(no=benefit_no)
        except ObjectDoesNotExist:
            return base_response_error(message='customer benefit not found', status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print("Error update customer benefit:", ex)
            return base_response_error(message="an error occur when trying to update a customer benefit",
                                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        serializer = self.get_serializer(promotion_instance, data=data, partial=True)

        if not serializer.is_valid():
            error = list(serializer.errors.values())[0]

            if isinstance(error, dict):
                error = list(error.values())[0]

            return base_response_error(
                message=error[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        instance = serializer.save()

        customer_group_list = MemberGroup.objects.values_list('no', flat=True)

        response_serializer = PromotionCustomerSerializer(
            instance, context={'customer_group_list': customer_group_list})

        return Response({'benefit': response_serializer.data})

    @extend_schema(
        methods=['DELETE'],
        summary="Delete a customer benefit",
        parameters=[
            OpenApiParameter(name='benefit_no', type=int, location=OpenApiParameter.PATH)
        ],
        responses={200: inline_serializer(name='BenefitDeleteResponse',
                                          fields={'benefit': PromotionDeleteSerializer()})},
        description="You can delete the generated benefits.")
    def destroy(self, request, benefit_no):
        try:
            self.get_queryset().get(no=benefit_no).delete()

            return Response({
                'benefit': {'shop_no': 1, 'benefit_no': int(benefit_no)}})
        except ObjectDoesNotExist:
            return base_response_error(message='Customer benefit not found', status=status.HTTP_404_NOT_FOUND)

        except Exception as ex:
            print('Error delete a customer benefit:', ex)
            return base_response_error(
                message='an error occur when trying to delete a customer benefit',
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
