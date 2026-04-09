from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q
from rest_framework import status
from rest_framework.decorators import action as decorator_action
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer

from categories.models import Category
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements

from categories.pagination import CategoryPaginator
from categories.serializers import (
    ListCategoriesRequestSerializer, CategorySerializer, RetrieveCategoryParamsSerializer,
    CountCategoriesQueryParamsSerializer, CountCategorySerializer, DeleteCategoryNoSerializer,
    CategoryCreateSerializer, CategoryUpdateSerializer
)
from categories.utils.utils import categories_field_mapping
from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Categories'])
class CategoryViewSet(ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = CategoryPaginator
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_category"]],
        "POST": [["write_category"]],
        "PUT": [["write_category"]],
        "DELETE": [["write_category"]],
    }

    lookup_field = 'category_no'

    def get_serializer_class(self):
        if self.action == 'create':
            return CategoryCreateSerializer
        elif self.action == 'update':
            return CategoryUpdateSerializer
        else:
            return CategorySerializer

    @extend_schema(
        operation_id="list_product_categories",
        methods=['GET'],
        summary="Retrieve a list of product categories",
        description="""Check the classification registered in the shopping mall as a list.

You can check the classification number and classification name of the classification.""",
        request=ListCategoriesRequestSerializer,
        parameters=[
            OpenApiParameter(name='limit', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Set the maximum number of search result.'),
            OpenApiParameter(name='offset', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Start location of list.'),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve categories with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve product categories using fields parameter',
                                                value='category_no,category_name,category_depth'),
                                 OpenApiExample(name='Example 2: Retrieve a list of product categories',
                                                value='')]),
            OpenApiParameter(name='category_no', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Category number of the category you want to read',
                             examples=[
                                 OpenApiExample(
                                     request_only=True,
                                     name='Example 1: Retrieve a specific categories with category_no parameter.',
                                     value='1001'),
                                 OpenApiExample(
                                     request_only=True,
                                     name='Example 2: Retrieve a list of product categories.',
                                     value='')])

        ],
        responses={200: CategorySerializer})
    def list(self, request):
        params = request.query_params
        params_serializer = ListCategoriesRequestSerializer(data=params)
        if not params_serializer.is_valid():
            return base_response_error(
                message=list(params_serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        fields = params_serializer.validated_data.get('fields', None)
        category_no = params_serializer.validated_data.get('category_no', None)

        if fields:
            # Retrieve a product categories with fields parameter
            model_fields = list(set(val for field in fields if field in categories_field_mapping
                                    for val in categories_field_mapping[field]))

            if category_no:
                categories = self.get_queryset().only(*model_fields).filter(no=category_no)
            else:
                categories = self.get_queryset().only(*model_fields).filter()
        else:
            if category_no:
                categories = self.get_queryset().filter(no=category_no)
            else:
                categories = self.get_queryset().filter()

        paginator = self.pagination_class()
        categories = paginator.paginate_queryset(categories, request)

        serializer = self.get_serializer(categories, many=True, fields=fields)

        return Response(data={'categories': serializer.data})

    @extend_schema(
        operation_id='retrieve_product_category',
        methods=['GET'],
        summary="Retrieve a product category",
        description="""Use the classification number to check the classification in detail.

You can retrieve the classification Depth, parent classification number, classification name, etc.""",
        request=RetrieveCategoryParamsSerializer,
        parameters=[
            OpenApiParameter(name='category_no', type=int, location=OpenApiParameter.PATH),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve a product category with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve a product category using fields parameter',
                                                value='category_no,category_name,category_depth'),
                                 OpenApiExample(name='Example 2: Retrieve a product category',
                                                value='')])
        ],
        responses={200: inline_serializer(name='CategoryRetrieveSerializer', fields={'category': CategorySerializer()})}
    )
    def retrieve(self, request, category_no):
        try:
            params = request.query_params
            params_serializer = RetrieveCategoryParamsSerializer(data=params)
            if not params_serializer.is_valid():
                return base_response_error(
                    message=list(params_serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            fields = params_serializer.validated_data.get('fields', None)
            if fields:
                # Retrieve a product category with fields parameter
                model_fields = list(set(val for field in fields if field in categories_field_mapping
                                        for val in categories_field_mapping[field]))

                queryset = self.get_queryset().only(*model_fields).get(no=category_no)
            else:
                queryset = self.get_queryset().get(no=category_no)
        except Exception as ex:
            print(ex)
            return base_response_error(message='category not found', status=status.HTTP_404_NOT_FOUND)
        serializer = self.get_serializer(queryset, fields=fields)
        return Response({'category': serializer.data})

    @extend_schema(methods=['GET'], summary="Retrieve a count of product categories",
                   description="Check the number of classifications registered in the shopping mall.",
                   parameters=[
                       # OpenApiParameter(
                       #     name='shop_no', type=str, location=OpenApiParameter.QUERY, required=False,
                       #     description='A unique number assigned to a store using the default store language or '
                       #                 'other languages'),
                       OpenApiParameter(
                           name='category_depth', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='Search for the category that you want to retrieve with its category depth.'),
                       OpenApiParameter(
                           name='category_no', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='Category number of the category you want to read'),
                       OpenApiParameter(
                           name='parent_category_no', type=str, location=OpenApiParameter.QUERY, required=False,
                           description="""You can search for the category with its parent category number.
If you want to search for main categories, enter “parent_category_number=1.”"""),
                       OpenApiParameter(
                           name='category_name', type=str, location=OpenApiParameter.QUERY, required=False,
                           description="Search for product categories of which names include the search query that "
                                       "you enter. The search query is case-insensitive.")

                   ],
                   responses={200: CountCategorySerializer})
    @decorator_action(detail=False, methods=['get'], url_path='count')
    def count(self, request):
        params = request.query_params
        params_serializer = CountCategoriesQueryParamsSerializer(data=params)
        if not params_serializer.is_valid():
            return base_response_error(
                message=list(params_serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        category_depth = params_serializer.validated_data.get('category_depth', None)
        category_no = params_serializer.validated_data.get('category_no', None)
        parent_category_no = params_serializer.validated_data.get('parent_category_no', None)
        category_name = params_serializer.validated_data.get('category_name', None)

        filters = Q()

        if category_depth:
            filters &= Q(level=category_depth)

        if category_no:
            filters &= Q(no=category_no)

        if parent_category_no:
            filters &= Q(big=parent_category_no)

        if category_name:
            filters &= Q(name__icontains=category_name)

        queryset = self.get_queryset().filter(filters)

        return Response({'count': queryset.count()})

    @extend_schema(methods=['POST'], summary="Create a product category",
                   description="""Register the classification with the shopping mall.

You must enter a classification name to register a classification.""",
                   examples=[
                       OpenApiExample(name='Example 1: Create a product category',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "parent_category_no": 1001,
                                              "category_name": "Sample Category",
                                              "display_type": "A"
                                          }}),

                       OpenApiExample(name='Example 2: Create a category using only category_name field',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "category_name": "Sample Category"
                                          }
                                      }),
                       OpenApiExample(name='Example 3: Create a child category using only parent_category_no field',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "parent_category_no": 1001,
                                              "category_name": "Sample Child Category"
                                          }
                                      }),
                       OpenApiExample(name='Example 1: Retrieve a product category',
                                      response_only=True,
                                      value={
                                          "category": {
                                              "shop_no": 1,
                                              "category_no": 1166,
                                              "category_depth": 1,
                                              "parent_category_no": 0,
                                              "category_name": "Sample Category",
                                              "display_type": "A",
                                              "full_category_name": {
                                                  "1": "Sample Category",
                                                  "2": None,
                                                  "3": None,
                                                  "4": None
                                              },
                                              "full_category_no": {
                                                  "1": 1166,
                                                  "2": None,
                                                  "3": None,
                                                  "4": None
                                              },
                                              "root_category_no": 1166,
                                              "use_main": None,
                                              "use_display": None,
                                              "display_order": None,
                                              "soldout_product_display": None,
                                              "sub_category_product_display": None,
                                              "hashtag_product_display": None,
                                              "hash_tags": None,
                                              "product_display_scope": None,
                                              "product_display_type": None,
                                              "product_display_key": None,
                                              "product_display_sort": None,
                                              "product_display_period": None,
                                              "normal_product_display_type": None,
                                              "normal_product_display_key": None,
                                              "normal_product_display_sort": None,
                                              "normal_product_display_period": None,
                                              "recommend_product_display_type": None,
                                              "recommend_product_display_key": None,
                                              "recommend_product_display_sort": None,
                                              "recommend_product_display_period": None,
                                              "new_product_display_type": None,
                                              "new_product_display_key": None,
                                              "new_product_display_sort": None,
                                              "new_product_display_period": None,
                                              "access_authority": "F"
                                          }
                                      }
                                      ),
                       OpenApiExample(name='Example 2: Retrieve a product category have parent category',
                                      response_only=True,
                                      value={
                                          "category": {
                                              "shop_no": 1,
                                              "category_no": 1167,
                                              "category_depth": 2,
                                              "parent_category_no": 1001,
                                              "category_name": "Sub category",
                                              "display_type": "A",
                                              "full_category_name": {
                                                  "1": "TOP",
                                                  "2": "Sub category",
                                                  "3": None,
                                                  "4": None
                                              },
                                              "full_category_no": {
                                                  "1": 1001,
                                                  "2": 1167,
                                                  "3": None,
                                                  "4": None
                                              },
                                              "root_category_no": 1001,
                                              "use_main": None,
                                              "use_display": None,
                                              "display_order": None,
                                              "soldout_product_display": None,
                                              "sub_category_product_display": None,
                                              "hashtag_product_display": None,
                                              "hash_tags": None,
                                              "product_display_scope": None,
                                              "product_display_type": None,
                                              "product_display_key": None,
                                              "product_display_sort": None,
                                              "product_display_period": None,
                                              "normal_product_display_type": None,
                                              "normal_product_display_key": None,
                                              "normal_product_display_sort": None,
                                              "normal_product_display_period": None,
                                              "recommend_product_display_type": None,
                                              "recommend_product_display_key": None,
                                              "recommend_product_display_sort": None,
                                              "recommend_product_display_period": None,
                                              "new_product_display_type": None,
                                              "new_product_display_key": None,
                                              "new_product_display_sort": None,
                                              "new_product_display_period": None,
                                              "access_authority": "F"
                                          }
                                      }
                                      )
                   ],
                   request=CategoryCreateSerializer,
                   responses={201: CategorySerializer})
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
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        # serializer.is_valid(raise_exception=True)

        instance_no = serializer.save()
        retrieve_instance = self.get_queryset().get(no=instance_no)
        response_serializer = CategorySerializer(retrieve_instance)

        return Response({'category': response_serializer.data}, status=status.HTTP_201_CREATED)

    @extend_schema(methods=['PUT'], summary="Update a product category",
                   description="""Modify the classification registered in the shopping mall using the classification 
                   number.

You can change the classification name and display status.""",
                   parameters=[OpenApiParameter(name='category_no', type=int, location=OpenApiParameter.PATH),],
                   examples=[
                       OpenApiExample(name='Example 1: Update a product category',
                                      request_only=True,
                                      value={
                                          "shop_no": 1,
                                          "request": {
                                              "category_name": "(large scale classification) Pants",
                                              "display_type": "A"
                                          }
                                      }),
                       OpenApiExample(name='Example 1: Update the category name',
                                      request_only=True,
                                      value={
                                          'shop_no': 1,
                                          'request': {
                                              "category_name": "(large scale classification) Pants"
                                          }
                                      }),
                   ],
                   responses={200: inline_serializer(
                       name='CategoryUpdateResponseSerializer', fields={'category': CategorySerializer()})})
    def update(self, request, category_no):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            category_instance = self.get_queryset().get(no=category_no)
        except ObjectDoesNotExist:
            return base_response_error(message='product category not found', status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print("Error update product category:", ex)
            return base_response_error(message="an error occur when trying to update a product category",
                                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        serializer = self.get_serializer(category_instance, data=data, partial=True)

        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        instance_no = serializer.save()
        retrieve_instance = self.get_queryset().get(no=instance_no)
        response_serializer = CategorySerializer(retrieve_instance)

        return Response({'category': response_serializer.data})

    @extend_schema(methods=['DELETE'], summary="Delete a product category",
                   description="Delete the classification registered in the shopping mall using the classification "
                               "number.",
                   parameters=[OpenApiParameter(name='category_no', type=int, location=OpenApiParameter.PATH),],
                   responses={200: inline_serializer(
                       name='CategoryDeleteSerializer', fields={'category': DeleteCategoryNoSerializer()})})
    def destroy(self, request, category_no):
        try:
            instance = self.get_queryset().get(no=category_no)
            instance.delete()
            # delete a category also delete their child
            self.get_queryset().filter(Q(big=category_no) | Q(mid=category_no) | Q(small=category_no)).delete()
            return Response({'category': {'category_no': category_no}})
        except ObjectDoesNotExist:
            return base_response_error(message='category not found', status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print('Error delete a product category:', ex)
            return base_response_error(
                message='an error occur when trying to delete a product category',
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
