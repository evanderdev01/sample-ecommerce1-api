from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
from rest_framework.viewsets import GenericViewSet
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer

from products.models.products_models import Product
from products.models.products_options_models import ProductOptionItem, ProductOptionSet, ProductOptionColorchip
from products.models.products_variants_models import ErpComplexOption
from products.serializers.products_options_serializers import (
    ProductOptionSerializer, ListOptionsQueryParamsSerializer, ProductOptionCreateSerializer,
    ProductOptionUpdateSerializer
)
from products.serializers.products_serializers import (
    DeleteProductSerializer
)
# from products.utils.utils import products_options_field_mapping
from sample_ecommerce_api.utils import base_response_error
from rest_framework import status, serializers
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements


@extend_schema(tags=['Products options'])
class ProductOptionViewSet(GenericViewSet):
    queryset = ProductOptionItem.objects.all()
    serializer_class = ProductOptionSerializer
    pagination_class = None
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_product"]],
        "POST": [["write_product"]],
        "PUT": [["write_product"]],
        "DELETE": [["write_product"]],
    }

    def get_serializer_class(self):
        if self.action == 'create':
            return ProductOptionCreateSerializer
        return super().get_serializer_class()

    @extend_schema(
        operation_id="retrieve_a_list_of_product_options",
        methods=['GET'],
        summary="Retrieve a list of product options",
        description="""You can look up the product's options as a list.""",
        parameters=[
            OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH),
            # OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
            #                  description='Retrieve products using fields parameter.',
            #                  examples=[
            #                      OpenApiExample(name='Example 1: Retrieve options with fields parameter',
            #                                     value='has_option,option_type,options'),
            #                      OpenApiExample(name='Example 2: Retrieve a list of product options',
            #                                     value='')]),
        ],
        responses={200: inline_serializer(
            name='ProductOptionListResponseSerializer', fields={"option": ProductOptionSerializer()})})
    def list_options(self, request, product_no):
        try:
            if not Product.objects.filter(no=product_no).exists():
                return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                           status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print('Error input product_no:', ex)
            return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                       status=status.HTTP_404_NOT_FOUND)
        params = request.query_params
        params_serializer = ListOptionsQueryParamsSerializer(data=params)
        params_serializer.is_valid(raise_exception=True)
        fields = params_serializer.validated_data.get('fields', None)

        # if fields:
        #     # Retrieve products using fields parameter
        #     model_fields = list(set(val for field in fields if field in products_options_field_mapping
        #                             for val in products_options_field_mapping[field]))
        #
        #     queryset = self.get_queryset().only(*model_fields).filter(pno=product_no)
        # else:

        queryset = self.get_queryset().filter(pno=product_no)
        chip_idx = queryset.values_list('chip_idx', flat=True).distinct()

        option_set = ProductOptionSet.objects.filter(pno=product_no).values()
        option_set_mapping = {}
        additional_option_set_mapping = {}

        opt_color_chip = ProductOptionColorchip.objects.filter(no__in=chip_idx).values(
            'no', 'code', "name", "updir", "upfile1")
        opt_color_chip_mapping = {chip['no']: chip for chip in opt_color_chip}

        for opt in option_set:
            if opt['otype'] not in ('4A', '4B'):
                option_set_mapping[(opt['no'])] = opt
            else:
                additional_option_set_mapping[(opt['no'])] = opt

        serializer = self.get_serializer(
            queryset, fields=fields,
            context={
                'product_no': product_no,
                'option_set_mapping': option_set_mapping,
                'opt_color_chip_mapping': opt_color_chip_mapping,
                'additional_option_set_mapping': additional_option_set_mapping
            })

        return Response({'option': serializer.data})

    @extend_schema(methods=['POST'], summary="Create product options",
                   description="""You can create and register options for the product. \n
When you register an option, the item is automatically created.""",
                   request=inline_serializer(
                       name='CreateProductOptionSerializer',
                       fields={
                           "shop_no": serializers.IntegerField(default=1, help_text="Shop number"),
                           "request": ProductOptionCreateSerializer()}
                   ),
                   parameters=[
                       OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH),],
                   responses={201: inline_serializer(name='CreateProductOptionResponse',
                                                     fields={"option": ProductOptionSerializer()})})
    def create(self, request, product_no):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            if not Product.objects.filter(no=product_no).exists():
                return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                           status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print('Error input product_no:', ex)
            return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                       status=status.HTTP_404_NOT_FOUND)

        try:
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                remote_ip = x_forwarded_for.split(',')[0].strip()  # Get the first IP address
            else:
                remote_ip = request.META.get('REMOTE_ADDR')
        except ValueError:
            remote_ip = ''

        serializer = self.get_serializer(data=data, context={'product_no': product_no, 'remote_ip': remote_ip})

        if not serializer.is_valid():
            errors = list(serializer.errors.values())[0]
            if isinstance(errors, dict):
                errors = errors[list(errors.keys())[0]]

            if isinstance(errors, list):
                if isinstance(errors[0], dict):
                    for error in errors:
                        if error:
                            return base_response_error(
                                message=error[list(error.keys())[0]][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        serializer.save()

        return Response({'option': serializer.data}, status=status.HTTP_201_CREATED)

    @extend_schema(methods=['PUT'], summary="Update product options",
                   description="""You can modify the product's options. \n
You can only modify option names and option values, additional input options and file attachment options, and you 
cannot add or delete option items.""",
                   request=inline_serializer(
                       name='UpdateProductOptionSerializer',
                       fields={
                           "shop_no": serializers.IntegerField(default=1, help_text="Shop number"),
                           "request": ProductOptionUpdateSerializer()}
                   ),
                   parameters=[
                       OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH),],
                   responses={200: inline_serializer(fields={"option": ProductOptionSerializer()},
                                                     name='UpdateProductOptionResponse')})
    def put(self, request, product_no):
        try:
            data = request.data['request']
        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            if not Product.objects.filter(no=product_no).exists():
                return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                           status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print('Error input product_no:', ex)
            return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                       status=status.HTTP_404_NOT_FOUND)

        try:
            option_instance = self.get_queryset().filter(pno=product_no)

        except ObjectDoesNotExist:
            return base_response_error(message="product not found", status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print(ex)
            return base_response_error(
                message='an error occur when trying to update a product option',
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        serializer = ProductOptionUpdateSerializer(
            option_instance, data=data, context={'product_no': product_no})

        if not serializer.is_valid():
            errors = list(serializer.errors.values())[0]
            if isinstance(errors, dict):
                errors = errors[list(errors.keys())[0]]

            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        serializer.save()

        chip_idx = option_instance.values_list('chip_idx', flat=True).distinct()

        option_set = ProductOptionSet.objects.filter(pno=product_no).values()
        option_set_mapping = {}
        additional_option_set_mapping = {}

        opt_color_chip = ProductOptionColorchip.objects.filter(no__in=chip_idx).values(
            'no', 'code', "name", "updir", "upfile1")
        opt_color_chip_mapping = {chip['no']: chip for chip in opt_color_chip}

        for opt in option_set:
            if opt['otype'] not in ('4A', '4B'):
                option_set_mapping[(opt['no'])] = opt
            else:
                additional_option_set_mapping[(opt['no'])] = opt

        serializer = ProductOptionSerializer(
            option_instance,
            context={
                'product_no': product_no,
                'option_set_mapping': option_set_mapping,
                'opt_color_chip_mapping': opt_color_chip_mapping,
                'additional_option_set_mapping': additional_option_set_mapping
            })

        return Response({'option': serializer.data})

    @extend_schema(methods=['DELETE'], summary="Delete a product option",
                   parameters=[
                       OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH), ],
                   description="""You can delete the product's options. \n
If you delete an option, the option function will be 'Disabled' and the items that were previously created will be 
deleted as well, so you need to be careful.""",
                   responses={200: inline_serializer(
                       name='DeleteProductOptionSerializer',
                       fields={"option": DeleteProductSerializer()})}
                   )
    def delete(self, request, product_no):
        try:
            if not Product.objects.filter(no=product_no).exists():
                return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                           status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print('Error input product_no:', ex)
            return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                       status=status.HTTP_404_NOT_FOUND)

        try:
            option_instance = self.get_queryset().filter(pno=product_no)

        except ObjectDoesNotExist:
            return base_response_error(message="product option not found", status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print(ex)
            return base_response_error(
                message='an error occur when trying to update a product option',
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        try:
            with transaction.atomic():
                option_instance.delete()
                ProductOptionSet.objects.filter(pno=product_no).delete()
                ErpComplexOption.objects.filter(pno=product_no).delete()
        except Exception as ex:
            print("Error delete option:", ex)
            return base_response_error(
                message='an error occur when trying to delete a product option',
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({'option': {'product_no': int(product_no)}})
