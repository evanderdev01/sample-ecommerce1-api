from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q
from rest_framework.decorators import action as decorator_action
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, inline_serializer

from products.models.products_filed_models import ProductFiled
from products.pagination.products_pagination import ProductPaginator
from products.serializers.products_serializers import (
    ProductSerializer, CountProductSerializer, DeleteProductSerializer, ListProductsQueryParamsSerializer,
    CountProductsQueryParamsSerializer, RetrieveProductParamsSerializer, ProductResourceSerializer,
    ProductCreateUpdateSerializer
)
from products.models.products_models import Product
from products.utils.utils import products_field_mapping, product_resource_field_mapping
from sample_ecommerce_api.utils import base_response_error
from rest_framework import status, serializers
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements


@extend_schema(tags=['Products'])
class ProductViewSet(ReadOnlyModelViewSet):
    """
    API endpoint that list all products
    """
    queryset = Product.objects.all()
    serializer_class = ProductResourceSerializer
    pagination_class = ProductPaginator
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_product"]],
        "POST": [["write_product"]],
        "PUT": [["write_product"]],
        "DELETE": [["write_product"]],
    }

    lookup_field = 'product_no'

    def get_serializer_class(self):
        if self.action == 'list':
            return ProductSerializer
        if self.action in ('create', 'update'):
            return ProductCreateUpdateSerializer
        if self.action == 'retrieve':
            return ProductResourceSerializer
        return super().get_serializer_class()

    @extend_schema(
        operation_id="retrieve_products_list",
        methods=['GET'],
        summary="Retrieve a list of products",
        description="""You can check the list of products created in the shopping mall.
        
You can check the product code, product name, price, etc.

If there are more than 5,000 products, you can't look it up with offset, so you can look it up if you use
the sin_product_no parameter. """,
        parameters=[
            OpenApiParameter(name='limit', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Set the maximum number of search result.'),
            OpenApiParameter(name='offset', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Start location of list.'),
            OpenApiParameter(name='since_product_no', type=int, location=OpenApiParameter.QUERY, required=False,
                             description='Search after a certain product number.'),
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve products using fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve products using fields parameter',
                                                value='product_no,product_name,product_code'),
                                 OpenApiExample(name='Example 2: Retrieve a list of products',
                                                value='')]),
            OpenApiParameter(name='product_no', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve multiple products.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve multiple products by product_no.',
                                                value='25, 34, 35'),
                                 OpenApiExample(name='Example 2: Retrieve a list of products',
                                                value='')])
        ],
        responses=ProductSerializer)
    def list(self, request):
        params = request.query_params
        params_serializer = ListProductsQueryParamsSerializer(data=params)

        if not params_serializer.is_valid():
            return base_response_error(
                message=list(params_serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        fields = params_serializer.validated_data.get('fields', None)
        embed = params_serializer.validated_data.get('embed', [])
        product_no = params_serializer.validated_data.get('product_no', None)
        custom_product_code = params_serializer.validated_data.get('custom_product_code', None)
        if fields:
            # Retrieve products using fields parameter
            model_fields = list(set(val for field in fields if field in products_field_mapping
                                    for val in products_field_mapping[field]))

            queryset = self.get_queryset().only(*model_fields)

            if custom_product_code:
                queryset = queryset.filter(code__in=custom_product_code)

            if product_no:
                queryset = queryset.filter(no__in=product_no)
        else:
            queryset = self.get_queryset()

            if custom_product_code:
                queryset = queryset.filter(code__in=custom_product_code)

            if product_no:
                queryset = queryset.filter(no__in=product_no)

        paginator = self.pagination_class()

        queryset = paginator.paginate_queryset(queryset, request)

        product_numbers = [product.no for product in queryset]

        product_filed = ProductFiled.objects.filter(pno__in=product_numbers).values('pno', 'fno', 'value')

        product_filed_mapping = {
            (filed['pno'], filed['fno']): filed['value'] for filed in product_filed
        }

        serializer = self.get_serializer(queryset, many=True, fields=fields, embed=embed,
                                         context={'product_filed_mapping': product_filed_mapping})

        return Response({'products': serializer.data})

    @extend_schema(
        operation_id='retrieve_product_resource',
        methods=['GET'],
        summary="Retrieve a product resource",
        description="""You can look up the products created in the shopping mall.
        
You can check the product code, your own product code, product name, product price, etc.""",
        parameters=[
            OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
                             description='Retrieve a product with fields parameter.',
                             examples=[
                                 OpenApiExample(name='Example 1: Retrieve a product resource using fields parameter',
                                                value='product_no,product_name,product_code'),
                                 OpenApiExample(name='Example 2: Retrieve a product resource',
                                                value='')]),
            OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH, required=True,)
        ],
        responses={200: inline_serializer(name='RetrieveProductResourceSerializer',
                                          fields={'product': ProductResourceSerializer()})}
    )
    def retrieve(self, request, product_no):
        try:
            params = request.query_params
            params_serializer = RetrieveProductParamsSerializer(data=params)
            params_serializer.is_valid(raise_exception=True)
            fields = params_serializer.validated_data.get('fields', None)
            embed = params_serializer.validated_data.get('embed', [])
            if fields:
                # Retrieve a product with fields parameter
                model_fields = list(set(val for field in fields if field in product_resource_field_mapping
                                        for val in product_resource_field_mapping[field]))

                queryset = self.get_queryset().only(*model_fields).get(no=product_no)
            else:
                queryset = self.get_queryset().get(no=product_no)
        except Exception as ex:
            print(ex)
            return base_response_error(message='product not found', status=status.HTTP_404_NOT_FOUND)
        product_filed = ProductFiled.objects.filter(pno=product_no).values('pno', 'fno', 'value')
        product_filed_mapping = {
            (filed['pno'], filed['fno']): filed['value'] for filed in product_filed
        }
        serializer = self.get_serializer(queryset, fields=fields, embed=embed,
                                         context={'product_filed_mapping': product_filed_mapping})
        return Response({'product': serializer.data})

    @extend_schema(methods=['GET'], summary="Retrieve a count of products",
                   description="""
You can check the total number of products registered in the shopping mall.
                   """,
                   parameters=[
                       OpenApiParameter(
                           name='product_no', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='Number of a product. You can search multiple item with comma'),
                       OpenApiParameter(
                           name='product_name', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='The search query is case-insensitive. You can search multiple item with comma'),
                       OpenApiParameter(
                           name='product_code', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='You can search multiple item with comma'),
                       OpenApiParameter(
                           name='created_start_date', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='If the start date is the same as the end date, results will be retrieved based '
                                       'on the date'),
                       OpenApiParameter(
                           name='created_end_date', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='If the end date is the same as the start date, results will be retrieved based '
                                       'on the date.'),
                       OpenApiParameter(
                           name='updated_start_date', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='If the start date is the same as the end date, results will be retrieved based '
                                       'on the date.'),
                       OpenApiParameter(
                           name='updated_end_date', type=str, location=OpenApiParameter.QUERY, required=False,
                           description='If the end date is the same as the start date, results will be retrieved based '
                                       'on the date.'),
                       OpenApiParameter(
                           name='since_product_no', type=int, location=OpenApiParameter.QUERY, required=False,
                           description='''Search products from after a certain product number. Can search regardless of 
                           offset.

※ Cannot use below parameter when using this search condition: product_no, sort, order, offset''')
                   ],
                   responses={200: CountProductSerializer})
    @decorator_action(detail=False, methods=['get'], url_path='count')
    def count(self, request):
        params = request.query_params
        params_serializer = CountProductsQueryParamsSerializer(data=params)
        params_serializer.is_valid(raise_exception=True)

        product_no = params_serializer.validated_data.get('product_no', None)
        product_name = params_serializer.validated_data.get('product_name', None)
        product_code = params_serializer.validated_data.get('product_code', None)

        created_start_date = params_serializer.validated_data.get('created_start_date', None)
        created_end_date = params_serializer.validated_data.get('created_end_date', None)
        updated_start_date = params_serializer.validated_data.get('updated_start_date', None)
        updated_end_date = params_serializer.validated_data.get('updated_end_date', None)

        since_product_no = params_serializer.validated_data.get('since_product_no', None)

        filters = Q()

        if product_no:
            filters &= Q(no__in=product_no)

        if product_code:
            filters &= Q(code__in=product_code)

        if product_name:
            name_filters = Q()
            for item in product_name:
                name_filters |= Q(name__icontains=item)
            filters &= name_filters

        # Combine filter conditions for created and updated dates
        date_filters = Q()
        if created_start_date is not None and created_end_date is not None:
            date_filters &= Q(reg_date__range=(created_start_date, created_end_date))

        if updated_start_date is not None and updated_end_date is not None:
            date_filters &= Q(edt_date__range=(updated_start_date, updated_end_date))

        # Apply filters to the queryset
        queryset = self.get_queryset().filter(filters & date_filters)

        # Filter by since_product_no
        if since_product_no:
            queryset = queryset.filter(no__gte=since_product_no)

        return Response({'count': queryset.count()})

    @extend_schema(methods=['POST'], summary="Create a product",
                   description="""You can register the product at the shopping mall.
                   
You can also register options while registering the product. """,
                   request=inline_serializer(
                       name='ProductCreateRequestSerializer',
                       fields={
                           'shop_no': serializers.IntegerField(required=False, default=1, help_text='Shop Number'),
                           'request': ProductCreateUpdateSerializer()}),
                   responses={200: inline_serializer(
                       name='ProductCreateResponseSerializer', fields={'product': ProductResourceSerializer()})})
    def create(self, request):
        try:
            data = request.data['request']
        except Exception as ex:
            print(ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        # try:
        #     fields = list(data.keys())
        #     fields = ['shop_no', 'product_no', 'product_code', *fields, 'created_date']
        # except Exception as ex:
        #     print("Error retrieve fields create:", ex)
        #     return base_response_error(
        #         message='Error input fields create product', status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        try:
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                remote_ip = x_forwarded_for.split(',')[0].strip()  # Get the first IP address
            else:
                remote_ip = request.META.get('REMOTE_ADDR')
        except ValueError:
            remote_ip = ''

        serializer = self.get_serializer(data=data, context={'product_filed_mapping': {}, 'remote_ip': remote_ip})

        if not serializer.is_valid():
            errors = list(serializer.errors.values())[0]
            if isinstance(errors, dict):
                errors = errors[list(errors.keys())[0]]

            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        instance = serializer.save()

        product_filed = ProductFiled.objects.filter(pno=instance.no).values('pno', 'fno', 'value')

        product_filed_mapping = {
            (filed['pno'], filed['fno']): filed['value'] for filed in product_filed
        }

        serializer_response = ProductResourceSerializer(
            instance, context={'product_filed_mapping': product_filed_mapping})

        return Response({'product': serializer_response.data})

    @extend_schema(methods=['PUT'], summary="Update a product",
                   description="""You can modify the product created in the shopping mall.
                   
You can modify display status, sales status, product name, etc.""",
                   parameters=[
                       OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH, required=True,),
                   ],
                   request=inline_serializer(
                       name='ProductUpdateRequestSerializer',
                       fields={'shop_no': serializers.IntegerField(required=False, default=1, help_text='Shop Number'),
                               'request': ProductCreateUpdateSerializer()}),
                   responses={200: inline_serializer(
                       name='ProductUpdateResponseSerializer', fields={'product': ProductResourceSerializer()})})
    def update(self, request, product_no):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        if not data:
            return base_response_error(
                message='Data for update is required', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            product_instance = self.get_queryset().get(no=product_no)
            fields = list(data.keys())
            fields = ['shop_no', 'product_no', 'product_code', *fields, 'updated_date']
            if 'add_category_no' in fields:  # if update add_category_no -> response should return category
                fields.append('category')
        except ObjectDoesNotExist:
            return base_response_error(message="product not found", status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print(ex)
            return base_response_error(
                message='an error occur when trying to update a product', status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        product_filed = ProductFiled.objects.filter(pno=product_no).values('pno', 'fno', 'value')

        product_filed_mapping = {
            (filed['pno'], filed['fno']): filed['value'] for filed in product_filed
        }

        serializer = self.get_serializer(product_instance, data=data, partial=True,
                                         context={'product_filed_mapping': product_filed_mapping})

        if not serializer.is_valid():
            errors = list(serializer.errors.values())[0]
            if isinstance(errors, dict):
                errors = errors[list(errors.keys())[0]]

            if isinstance(errors, list):
                for error in errors:
                    if error:
                        if isinstance(error, dict):
                            return base_response_error(
                                message=error[list(error.keys())[0]][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)
                        return base_response_error(message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        instance = serializer.save()

        serializer_response = ProductResourceSerializer(
            instance, context={'product_filed_mapping': product_filed_mapping}, fields=fields)

        return Response({'product': serializer_response.data})

    @extend_schema(methods=['DELETE'], summary="Delete a product",
                   parameters=[
                       OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH, required=True,),
                   ],
                   description="""You can delete the product created in the shopping mall.
                   
When you delete a product, options (items) are also deleted at the bottom of the product.""",
                   responses={200: inline_serializer(name='DeleteProductResponseSerializer',
                                                     fields={'product': DeleteProductSerializer()})})
    def destroy(self, request, product_no):
        try:
            instance = self.get_queryset().get(no=product_no)
            instance.delete()
            return Response({'product': {'product_no': product_no}})
        except ObjectDoesNotExist:
            return base_response_error(message='product not found', status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print('Error delete a product:', ex)
            return base_response_error(
                message="an error occur when trying to delete a product", status=status.HTTP_500_INTERNAL_SERVER_ERROR)
