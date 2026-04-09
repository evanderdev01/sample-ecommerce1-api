from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet

from boards.models import IntraBoardConfig
from boards.serializers import BoardSerializer, BoardRequestSerializer
from boards.utils.utils import boards_field_mapping


class BoardViewSet(ReadOnlyModelViewSet):
    queryset = IntraBoardConfig.objects.all()
    serializer_class = BoardSerializer
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_community"]],
        "POST": [["write_community"]],
        "PUT": [["write_community"]],
        "DELETE": [["write_community"]],
    }

    @extend_schema(
            operation_id="list_of_boards",
            methods=['GET'],
            summary="Retrieve a list of boards",
            description="""Check the classification registered in the shopping mall as a list.
    You can check the classification number and classification name of the classification.""",
            request=BoardRequestSerializer,
            parameters=[
                OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                                 description='Retrieve boards with fields parameter.',
                                 examples=[
                                     OpenApiExample(name='Example 1: Retrieve boards using fields parameter',
                                                    value='board_no,board_name,use_board'),
                                     OpenApiExample(name='Example 2: Retrieve a list of boards',
                                                    value='')]),

            ],

            responses={200: BoardSerializer})
    def list(self, request):
        params = request.query_params
        params_serializer = BoardRequestSerializer(data=params)
        params_serializer.is_valid(raise_exception=True)

        fields = params_serializer.validated_data.get('fields', None)
        # shop_no = params_serializer.validated_data.get('shop_no', None)

        if fields:
            # Retrieve a boards with fields parameter
            model_fields = [boards_field_mapping[field] for field in fields if field in boards_field_mapping]

            boards = self.get_queryset().only(*model_fields)
        else:

            boards = self.get_queryset()

        serializer = self.get_serializer(boards, many=True, fields=fields)

        return Response(data={'boards': serializer.data}, status=status.HTTP_200_OK)
