import datetime

from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework.response import Response
from rest_framework import status, mixins
from rest_framework.viewsets import GenericViewSet

from points.models.points_models import Milage
from points.pagination import PointPaginator
from points.serializers.points_serializers import MilageCreateSerializer, MilageSerializer, MilageQueryParamsSerializer
from points.utils.utils import mileages_points_field_mapping
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Points'])
class PointViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, GenericViewSet):
    queryset = Milage.objects.all()
    pagination_class = PointPaginator
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_mileage"]],
        "POST": [["write_mileage"]],
        "PUT": [["write_mileage"]],
        "DELETE": [["write_mileage"]],
    }

    def get_serializer_class(self):
        if self.action == 'create':
            return MilageCreateSerializer
        elif self.action == 'list':
            return MilageSerializer

    @extend_schema(
        methods=['GET'],
        summary="Retrieve points",
        parameters=[
            # OpenApiParameter(
            #     name='shop_no', type=int, location=OpenApiParameter.QUERY, default=1, required=False,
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
                    OpenApiExample(name='Example 1: Retrieve points using fields parameter',
                                   value='case,member_id,reason'),
                    OpenApiExample(name='Example 2: Retrieve a list of points',
                                   value='')]
            ),
            OpenApiParameter(name='limit', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Set the maximum number of search result.'),
            OpenApiParameter(name='offset', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Start location of list.'),
            OpenApiParameter(
                name='member_id', type=datetime.date, location=OpenApiParameter.QUERY, required=False,
                description="Member ID"),
        ],
        responses={200: MilageSerializer()},
        description="""You can inquire about the members' reserves.

You can inquire the type and reason for each of the paid or deducted reserves.""")
    def list(self, request):
        request_serializer = MilageQueryParamsSerializer(data=request.query_params)

        if not request_serializer.is_valid():
            return base_response_error(
                message=list(request_serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        member_id = request_serializer.validated_data.get('member_id', None)
        start_date = request_serializer.validated_data.get('start_date')
        end_date = request_serializer.validated_data.get('end_date')
        fields = request_serializer.validated_data.get('fields', None)

        filters = Q()

        if start_date > end_date:
            return base_response_error(
                message='[point start_date] cannot be greater than [credit end_date]. (parameter.start_date)',
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        date_filters = Q(reg_date__range=(start_date, end_date))

        if member_id is not None:
            filters &= Q(member_id=member_id)

        if fields is not None:
            model_fields = list(set(val for field in fields if field in mileages_points_field_mapping
                                    for val in mileages_points_field_mapping[field]))

            points = self.get_queryset().only(*model_fields).filter(filters & date_filters)
        else:
            points = self.get_queryset().filter(filters & date_filters)

        paginator = self.pagination_class()

        points = paginator.paginate_queryset(points, request)

        serializer = self.get_serializer(points, many=True, fields=fields)
        return Response(data={'points': serializer.data})

    @extend_schema(
        methods=['POST'],
        summary="Issue and deduct points",
        description="You can increase or deduct members' reserves.",
        examples=[OpenApiExample(name='Example 1: Increase point of a certain customer using only member_id, '
                                      'amount, and type fields',
                                 request_only=True,
                                 value={
                                     "shop_no": 1,
                                     "request": {"member_id": "testuser", "amount": "10.00", "type": "increase",
                                                 "reason": "New increase promotion"}
                                 }),
                  OpenApiExample(name='Example 2: Decrease point of a certain customer using only member_id, '
                                      'amount, and type fields',
                                 request_only=True,
                                 value={
                                     "shop_no": 1,
                                     "request": {"member_id": "testuser", "amount": "10.00", "type": "decrease",
                                                 "reason": "New decrease promotion"}
                                 }),
                  ],
        responses={201: inline_serializer(
            name='MilageCreateResponseSerializer', fields={'points': MilageSerializer()})},
    )
    def create(self, request):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        serializer = self.get_serializer(data=data)

        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )
        try:
            point = serializer.save()
            point_instance = self.get_queryset().get(no=point)
            response_serializer = self.get_serializer(point_instance)
        except Exception as ex:
            print('Error save mileage:', ex)
            return base_response_error(
                message="Failed to issue or deduct mileage. Please try again later",
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        return Response({'points': response_serializer.data}, status=status.HTTP_201_CREATED)
