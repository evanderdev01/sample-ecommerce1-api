from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes, inline_serializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, mixins

from orders.models.orders_models import Order, OrderPayment
from orders.serializers.refund_serializers import RefundSerializer, RefundRetrieveSerializer
from sample_ecommerce_api.utils import base_response_error
from dateutil.parser import parse as parse_datetime


# Create your views here.
@extend_schema(tags=['Refunds'])
class RefundViewSet(mixins.RetrieveModelMixin, GenericViewSet):
    queryset = OrderPayment.objects.all()
    serializer_class = RefundSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_order"]],
    }

    @extend_schema(
        methods=['GET'],
        summary="Retrieve a list of refunds",
        parameters=[
            OpenApiParameter(name='start_date', required=True, type=OpenApiTypes.DATETIME,
                             description='Start date for filtering refunds', ),
            OpenApiParameter(name='end_date', required=True, type=OpenApiTypes.DATETIME,
                             description='End date for filtering refunds'),
            OpenApiParameter(name='fields', required=False, type=OpenApiTypes.STR,
                             description='Comma-separated list of fields to include in the response'),
            OpenApiParameter(name='limit', required=False, type=OpenApiTypes.INT,
                             description='Limit the number of results'),
            OpenApiParameter(name='offset', required=False, type=OpenApiTypes.INT,
                             description='Offset the results'),
            OpenApiParameter(name='order_id', required=False, type=OpenApiTypes.STR,
                             description='Comma-separated list of order IDs to filter'),
        ],
        responses={200: inline_serializer(
            name='RefundListResponseSerializer', fields={'refunds': RefundSerializer(many=True)})},
        description="""You can look up orders that are in a refund-related state in a list.
You can inquire about the member's email, order date, and refund receipt date."""
    )
    def list_refunds(self, request):
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        order_ids = request.query_params.get('order_id')

        if not start_date or not end_date:
            return Response(
                {"error": {"code": 400, "message": "start_date and end_date are required fields."}},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            start_date = parse_datetime(start_date)
            end_date = parse_datetime(end_date)
        except ValueError:
            return Response({"error": {"code": 422, "message": "Invalid date format."}}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if start_date >= end_date:
            return Response({"error": {"code": 422, "message": "start_date must be earlier than end_date."}}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        start_timestamp = int(start_date.timestamp())
        end_timestamp = int(end_date.timestamp())

        filtered_payments = OrderPayment.objects.exclude(pno2='@@').filter(amount__lt=0, reg_date__range=(start_timestamp, end_timestamp))

        if order_ids:
            order_ids_list = order_ids.split(',')
            filtered_payments = filtered_payments.filter(ono__in=order_ids_list)

        if not filtered_payments.exists():
            return Response({"error": {"code": 404, "message":"No valid refunds found"}}, status=status.HTTP_404_NOT_FOUND)

        fields = request.query_params.get('fields')
        if fields:
            fields = fields.split(',')

        limit = request.query_params.get('limit', 10)
        offset = request.query_params.get('offset', 0)

        try:
            limit = int(limit)
            offset = int(offset)
        except ValueError:
            return Response({"error": {"code": 422, "message": "Invalid limit or offset value."}}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if limit < 1 or limit > 500:
            return Response({"error": {"code": 422, "message": "limit must be between 1 and 500."}}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if offset < 0 or offset > 15000:
            return Response({"error": {"code": 422, "message": "offset must be between 0 and 15000."}}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        if limit:
            limit = int(limit)
            filtered_payments = filtered_payments[:limit]

        if offset:
            offset = int(offset)
            filtered_payments = filtered_payments[offset:]

        self.orders = {payment.ono: Order.objects.get(ono=payment.ono) for payment in filtered_payments}

        serializer = RefundSerializer(filtered_payments, many=True, context={'orders': self.orders}, fields = fields)
        return Response({'refunds': serializer.data}, status=status.HTTP_200_OK)

    @extend_schema(
        methods=['GET'],
        summary="Retrieve a refund",
        parameters=[
            OpenApiParameter(name='refund_code', required=True, type=OpenApiTypes.STR, location=OpenApiParameter.PATH,
                             description='Refund code to retrieve the refund', ),
        ],
        responses={200: inline_serializer(
            name='RefundRetrieveResponseSerializer', fields={'refund': RefundRetrieveSerializer()})},
        description="""You can inquire about information about a specific refund number.
You can inquire about the reason for the refund, refund payment allowance, etc."""
    )
    def retrieve(self, request, refund_code=None):
        fields = request.query_params.get('fields')
        embed = request.query_params.get('embed')

        if fields:
            fields = fields.split(',')
        else:
            fields = None

        if embed:
            embed = embed.split(',')
        else:
            embed = None

        if not refund_code.startswith('C') or len(refund_code) < 2:
            return base_response_error(
                message="Invalid refund_code format.", status=status.HTTP_400_BAD_REQUEST)

        order_id = refund_code[1:]

        # Fetch the order using the extracted order_id
        try:
            order = Order.objects.get(ono=order_id)
        except Order.DoesNotExist:
            return Response(
                {"error": {"code": 404, "message": f"Order with order_id {order_id} not found."}},
                status=status.HTTP_404_NOT_FOUND
            )

        payments = OrderPayment.objects.filter(ono=order.ono, amount__lt=0)

        if not payments.exists():
            return base_response_error(
                message=f"No refund found for order_id {order_id}.", status=status.HTTP_404_NOT_FOUND)

        seen_pno2 = set()
        unique_payments = []
        for payment in payments:
            if payment.pno2 not in seen_pno2:
                unique_payments.append(payment)
                seen_pno2.add(payment.pno2)

        serializer = RefundRetrieveSerializer(
            instance=unique_payments, fields=fields, embed=embed, context={'order': order, 'payments': unique_payments})
        return Response({'refund': serializer.data})
