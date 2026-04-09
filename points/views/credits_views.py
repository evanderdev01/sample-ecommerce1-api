import datetime

from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework.response import Response
from rest_framework import mixins, status
from rest_framework.viewsets import GenericViewSet

from points.models.credits_models import Emoney
from points.pagination import CreditPaginator
from points.serializers.credits_serializers import CreditSerializer, CreditQueryParamsSerializer
from points.utils.utils import mileages_credits_field_mapping
from users.models import Manager
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Credits'])
class CreditViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = Emoney.objects.all()
    pagination_class = CreditPaginator
    serializer_class = CreditSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_mileage"]],
        "POST": [["write_mileage"]],
        "PUT": [["write_mileage"]],
        "DELETE": [["write_mileage"]],
    }

    @extend_schema(
        methods=['GET'],
        summary="Retrieve a list of credits by date range",
        parameters=[
            # OpenApiParameter(
            #     name='shop_no', type=int, location=OpenApiParameter.QUERY, default=1, required=True,
            #     description='Shop Number'),
            OpenApiParameter(
                name='start_date', type=datetime.date, location=OpenApiParameter.QUERY, required=True,
                description="Search Start Date"),
            OpenApiParameter(
                name='end_date', type=datetime.date, location=OpenApiParameter.QUERY, required=True,
                description="Search End Date"),
            OpenApiParameter(
                name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                description="Retrieve points with fields parameter",
                examples=[
                    OpenApiExample(name='Example 1: Retrieve credits using fields parameter',
                                   value='case,member_id,reason'),
                    OpenApiExample(name='Example 2: Retrieve a list of credits',
                                   value='')]
            ),
            OpenApiParameter(name='limit', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Set the maximum number of search result.'),
            OpenApiParameter(name='offset', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Start location of list.'),
            OpenApiParameter(
                name='admin_id', type=str, location=OpenApiParameter.QUERY, required=False,
                examples=[
                    OpenApiExample(name='Example 1: Retrieve a specific credits with admin_id parameter',
                                   value='admin'),
                    OpenApiExample(name='Example 2: Retrieve a list of credits',
                                   value='')],
                description="Admin ID"),
            OpenApiParameter(
                name='case', type=str, location=OpenApiParameter.QUERY, required=False,
                examples=[
                    OpenApiExample(name='Example 1: Retrieve a specific credits with case parameter',
                                   value='D'),
                    OpenApiExample(name='Example 2: Retrieve a list of credits',
                                   value='')
                ],
                description="Cases for issuing credits"
            )
        ],
        responses={200: CreditSerializer()},
        description="""You can inquire about the members' reserves.

You can inquire the type and reason for each of the paid or deducted reserves.""")
    def list(self, request):
        request_serializer = CreditQueryParamsSerializer(data=request.query_params)
        if not request_serializer.is_valid():
            return base_response_error(
                message=list(request_serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        admin_id = request_serializer.validated_data.get('admin_id', None)
        case = request_serializer.validated_data.get('case', None)
        start_date = request_serializer.validated_data.get('start_date')
        end_date = request_serializer.validated_data.get('end_date')
        fields = request_serializer.validated_data.get('fields', None)

        filters = Q()

        if start_date > end_date:
            return base_response_error(
                message='[credit start_date] cannot be greater than [credit end_date]. (parameter.start_date)',
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        date_filters = Q(reg_date__range=(start_date, end_date))

        if admin_id is not None:
            filters &= Q(admin_id=admin_id)

        if case is not None:
            filters &= Q(mtype=case)

        if fields is not None:
            model_fields = list(set(val for field in fields if field in mileages_credits_field_mapping
                                    for val in mileages_credits_field_mapping[field]))

            points = self.get_queryset().only(*model_fields).filter(filters & date_filters)
        else:
            points = self.get_queryset().filter(filters & date_filters)

        paginator = self.pagination_class()

        points = paginator.paginate_queryset(points, request)
        admin_mapping = {}
        if fields is None or 'admin_name' in fields:
            admin_ids = [point.admin_id for point in points]
            admin_names = Manager.objects.filter(admin_id__in=admin_ids).values('admin_id', 'name')
            admin_mapping = {admin['admin_id']: admin['name'] for admin in admin_names}

        serializer = self.get_serializer(
            points, many=True, fields=fields, context={'admin_mapping': admin_mapping})
        return Response(data={'credits': serializer.data})

