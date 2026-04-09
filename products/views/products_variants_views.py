from django.core.exceptions import ObjectDoesNotExist
from rest_framework.viewsets import GenericViewSet, mixins
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer, OpenApiExample

from products.models.products_models import Product
from products.models.products_options_models import ProductOptionSet, ProductOptionItem
from products.models.products_variants_models import ErpComplexOption
from products.serializers.products_options_serializers import ListOptionsQueryParamsSerializer

from products.serializers.products_variants_serializers import (
    ProductVariantSerializer, ProductVariantCustomSerializer, DeleteProductVariantDataSerializer,
    ProductVariantUpdateSerializer, ProductVariantBulkUpdateSerializer
)
# from products.utils.constant import CONST_MAPPING_PRODUCT_OPTION_TYPE
from sample_ecommerce_api.utils import base_response_error
from rest_framework import status, serializers
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements
from itertools import product


@extend_schema(tags=['Products variants'])
class ProductVariantViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = ErpComplexOption.objects.all()
    serializer_class = ProductVariantSerializer
    pagination_class = None
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_product"]],
        "POST": [["write_product"]],
        "PUT": [["write_product"]],
        "DELETE": [["write_product"]],
    }

    lookup_field = 'variant_code'

    @extend_schema(
        operation_id="retrieve_a_list_of_product_variants",
        methods=['GET'],
        summary="Retrieve a list of product variants",
        description="""You can look up the items of the product as a list.
You can check the product item code, display status, sales status, etc.""",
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
        responses=inline_serializer(
            name='ProductVariantListResponseSerializer', fields={'variants': ProductVariantSerializer(many=True)}))
    def list_variants(self, request, product_no):
        try:
            product_instance = Product.objects.only('no', 'ea_type').get(no=product_no)
        except Exception as ex:
            print('Product not found:', ex)
            return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                       status=status.HTTP_404_NOT_FOUND)
        params = request.query_params
        params_serializer = ListOptionsQueryParamsSerializer(data=params)
        params_serializer.is_valid(raise_exception=True)
        fields = params_serializer.validated_data.get('fields', None)
        embed = params_serializer.validated_data.get('embed', [])

        # if fields:
        #     # Retrieve products using fields parameter
        #     model_fields = list(set(val for field in fields if field in products_options_field_mapping
        #                             for val in products_options_field_mapping[field]))
        #
        #     queryset = self.get_queryset().only(*model_fields).filter(pno=product_no)
        # else:

        option_items = ProductOptionItem.objects.filter(pno=product_no).values('no', 'opno', 'iname', 'add_price')

        option_sets = ProductOptionSet.objects.filter(
            pno=product_no).values('no', 'name')

        option_set_mapping = {option['no']: option['name'] for option in option_sets}
        options = []
        for item in option_items:
            options.append({
                'no': item['no'],
                'name': option_set_mapping[item['opno']],
                'value': item['iname'],
                'add_price': item['add_price'],
            })

        options_mapping = {option.pop('no'): option for option in options}

        if product_instance.ea_type == "1":

            queryset = self.get_queryset().filter(pno=product_no)

            serializer = self.get_serializer(
                queryset, many=True, fields=fields, embed=embed,
                context={
                    'options_mapping': options_mapping,
                    'product_stat_mapping': product_instance.stat
                })
        else:

            option_items_lists = [ProductOptionItem.objects.filter(opno=option_set['no']).order_by('no')
                                  for option_set in option_sets]

            if len(option_items_lists) > 1:
                combinations = list(product(*option_items_lists))
            else:
                combinations = [(item,) for item_list in option_items_lists for item in item_list]

            variants = []
            for combo in combinations:
                variant_code_parts = [product_no] + [item.no for item in combo]
                variant_code = '-'.join(map(str, variant_code_parts))
                additional_amount = sum([item.add_price for item in combo])

                variants.append({
                    'variant_code': variant_code,
                    'options': [options_mapping[item.no] for item in combo],
                    'additional_amount': additional_amount
                })

            if not combinations:
                variants.append({
                    'variant_code': f"{product_no}",
                    'options': None,
                })
            serializer = ProductVariantCustomSerializer(
                data=variants, many=True, fields=fields, embed=embed,
                context={'product_no': product_instance.no})
            serializer.is_valid()
        return Response({'variants': serializer.data})

    @extend_schema(
        operation_id="retrieve_a_product_variant",
        methods=['GET'],
        summary="Retrieve a product variant",
        description="""You can look up specific items of the product.
You can inquire option information, your own item code, display and sales status.""",
        parameters=[
            OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH),
            OpenApiParameter(name='variant_code', type=str, location=OpenApiParameter.PATH),
            # OpenApiParameter(name='fields', type=str, location=OpenApiParameter.QUERY, required=False,
            #                  description='Retrieve products using fields parameter.',
            #                  examples=[
            #                      OpenApiExample(name='Example 1: Retrieve options with fields parameter',
            #                                     value='has_option,option_type,options'),
            #                      OpenApiExample(name='Example 2: Retrieve a list of product options',
            #                                     value='')]),
        ],
        responses=inline_serializer(
            name='ProductVariantRetrieveResponseSerializer', fields={'variant': ProductVariantSerializer()}))
    def retrieve(self, request, product_no, variant_code):
        try:
            product_instance = Product.objects.only('no', 'ea_type', 'stat').get(no=product_no)
        except Exception as ex:
            print('Product not found:', ex)
            return base_response_error(message='[product_no] is not found. (parameter.product_no)',
                                       status=status.HTTP_404_NOT_FOUND)
        params = request.query_params
        params_serializer = ListOptionsQueryParamsSerializer(data=params)
        params_serializer.is_valid(raise_exception=True)
        fields = params_serializer.validated_data.get('fields', None)
        embed = params_serializer.validated_data.get('embed', [])

        option_sets = ProductOptionSet.objects.filter(
            pno=product_no).values('no', 'name')
        option_items = ProductOptionItem.objects.filter(pno=product_no).values('no', 'opno', 'iname', 'add_price')
        option_set_mapping = {option['no']: option['name'] for option in option_sets}
        options = []
        for item in option_items:
            options.append({
                'no': item['no'],
                'name': option_set_mapping[item['opno']],
                'value': item['iname'],
                'add_price': item['add_price'],
            })

        options_mapping = {option.pop('no'): option for option in options}

        if product_instance.ea_type == "1":
            try:
                variant = self.get_queryset().only('barcode', 'opts', 'qty', 'safe_stock_qty', 'pno').get(
                    pno=product_no, barcode=variant_code)
                opts = [int(opt) for opt in variant.opts.split('_') if opt != '']
                options = []
                for option in opts:
                    options.append(option_set_mapping.get(option, None))

                serializer = self.get_serializer(
                    variant, fields=fields, embed=embed,
                    context={
                        'options_mapping': options_mapping,
                        'product_stat_mapping': product_instance.stat
                    })

                return Response({'variant': serializer.data, 'status': status.HTTP_200_OK})

            except ObjectDoesNotExist:
                return base_response_error(message='product variant not found', status=status.HTTP_404_NOT_FOUND)
        else:
            try:
                option_items_lists = [
                    ProductOptionItem.objects.only('no').filter(opno=option_set['no']).order_by('no')
                    for option_set in option_sets]

                if len(option_items_lists) > 1:
                    combinations = list(product(*option_items_lists))
                else:
                    combinations = [(item,) for item_list in option_items_lists for item in item_list]

                variants = []
                for combo in combinations:
                    parts = [product_no] + [item.no for item in combo]
                    vcode = '-'.join(map(str, parts))

                    variants.append(vcode)

                if not combinations:
                    variants.append(f"{product_no}")

                if variant_code not in variants:
                    return base_response_error(
                        message='product variant not found (parameter.variant_code)', status=status.HTTP_404_NOT_FOUND)

                variant_code_parts = variant_code.split('-')
                variant_code_parts = [int(part) for part in variant_code_parts]

                option_items = [ProductOptionItem.objects.get(no=no) for no in variant_code_parts[1:]]

                variant_details = {
                    'variant_code': variant_code,
                    'options': [{'name': options_mapping[item.no].get("name", None), 'value': item.iname}
                                for item in option_items],
                    'additional_amount': sum([item.add_price for item in option_items])
                }

                # Serialize the variant details
                serializer = ProductVariantCustomSerializer(data=variant_details, fields=fields, embed=embed,
                                                            context={'product_no': product_instance.no})
                serializer.is_valid()

            except Exception as ex:
                print("Error retrieve variant code:", ex)
                return base_response_error(message='[variant_code] is not found. (parameter.variant_code)',
                                           status=status.HTTP_404_NOT_FOUND)

            return Response({'variant': serializer.data})

    @extend_schema(methods=['PUT'], summary="Update a product variant",
                   operation_id="update_product_variant",
                   description="""You can modify certain items of the product. \n
You can modify your own item code, display status, sales status, and additional amount.""",
                   parameters=[
                       OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH),
                       OpenApiParameter(name='variant_code', type=str, location=OpenApiParameter.PATH),
                   ],
                   examples=[
                       OpenApiExample(
                           name='Update a product variant',
                           request_only=True,
                           value={
                               'shop_no': 1,
                               'request': {
                                   'quantity': 15,
                                   'safety_inventory': 10,
                                   "display": "T",
                                   "selling": "F",
                               }
                           }
                       ),
                       OpenApiExample(
                           name='Update a product variant response',
                           response_only=True,
                           value={
                               "variant": {
                                   "shop_no": 1,
                                   "variant_code": "P000000R000A",
                                   "options": [
                                       {
                                           "name": "Color",
                                           "value": "Black"
                                       },
                                       {
                                           "name": "Size",
                                           "value": "L"
                                       }
                                   ],
                                   "custom_variant_code": "OPTION_CUSTOM_CODE",
                                   "duplicated_custom_variant_code": "F",
                                   "display": "T",
                                   "selling": "F",
                                   "additional_amount": "0.00",
                                   "inventories": {
                                       "shop_no": 1,
                                       "variant_code": "P000000R000A",
                                       "quantity": 15,
                                       "use_inventory": "T",
                                       "important_inventory": "A",
                                       "inventory_control_type": "B",
                                       "display_soldout": "T",
                                       "safety_inventory": 10
                                   }
                               }
                           }
                       )
                   ],
                   responses={200: ProductVariantSerializer})
    def update(self, request, product_no, variant_code):
        try:
            data = request.data['request']

        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            product_instance = Product.objects.only('no', 'ea_type', 'stat').get(no=product_no)
        except Exception as ex:
            print('Error input product_no:', ex)
            return base_response_error(
                message='Product not found. (parameter.product_no)', status=status.HTTP_404_NOT_FOUND)

        try:
            if product_instance.ea_type != "1":
                return base_response_error(
                    message='This product does not use inventory management.', status=status.HTTP_404_NOT_FOUND)
            variant_instance = self.get_queryset().only(
                'barcode', 'opts', 'qty', 'safe_stock_qty', 'pno').get(pno=product_no, barcode=variant_code)

        except ObjectDoesNotExist:
            return base_response_error(
                message="Product variant not found. (parameter.variant_code)", status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print(ex)
            return base_response_error(
                message='An error occur when trying to update a product option',
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        serializer = ProductVariantUpdateSerializer(
            variant_instance, data=data, partial=True, context={'product_instance': product_instance})

        if not serializer.is_valid():
            errors = list(serializer.errors.values())[0]
            return base_response_error(
                message=errors[0], status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        instance = serializer.save()

        option_sets = ProductOptionSet.objects.filter(
            pno=product_no).values('no', 'name')
        option_items = ProductOptionItem.objects.filter(pno=product_no).values('no', 'opno', 'iname', 'add_price')
        option_set_mapping = {option['no']: option['name'] for option in option_sets}
        options = []
        for item in option_items:
            options.append({
                'no': item['no'],
                'name': option_set_mapping[item['opno']],
                'value': item['iname'],
                'add_price': item['add_price'],
            })

        options_mapping = {option.pop('no'): option for option in options}

        opts = [int(opt) for opt in instance.opts.split('_') if opt != '']
        options = []
        for option in opts:
            options.append(option_set_mapping.get(option, None))

        serializer = ProductVariantSerializer(
            instance, embed=['inventories'],
            context={
                'options_mapping': options_mapping,
                'product_stat_mapping': product_instance.stat
            })

        return Response({'variant': serializer.data})

    @extend_schema(methods=['PUT'], summary="Update multiple product variants",
                   description="""It is an variants update API which can modify several items of one product at
                    a time.""",
                   operation_id="bulk_update_product_variants",
                   examples=[
                       OpenApiExample(
                           name='Update multiple product variants',
                           request_only=True,
                           value={
                               'shop_no': 1,
                               'requests': [
                                   {
                                       'variant_code': 'P000000P000B',
                                       'quantity': 15,
                                       'safety_inventory': 6,
                                       "display": "T",
                                       "selling": "F",
                                   },
                                   {
                                       'variant_code': 'P000000P000C',
                                       'quantity': 15,
                                       'safety_inventory': 7,
                                       "display": "T",
                                       "selling": "F",
                                   }
                               ]
                           }
                       ),
                       OpenApiExample(
                           name='Update multiple product variants response',
                           response_only=True,
                           value={
                               "variants": [
                                   {
                                       "shop_no": 1,
                                       "variant_code": "P000000P000B",
                                       "custom_variant_code": "OPTION_CUSTOM_CODE",
                                       "options": [
                                           {
                                               "name": "Color",
                                               "value": "Black"
                                           },
                                           {
                                               "name": "Size",
                                               "value": "L"
                                           }
                                       ],
                                       "display": "T",
                                       "selling": "F",
                                       "additional_amount": "0.00",
                                       "inventories": {
                                           "shop_no": 1,
                                           "variant_code": "P000000P000B",
                                           "quantity": 15,
                                           "use_inventory": "T",
                                           "important_inventory": "A",
                                           "inventory_control_type": "B",
                                           "display_soldout": "T",
                                           "safety_inventory": 6
                                       }
                                   },
                                   {
                                       "shop_no": 1,
                                       "variant_code": "P000000P000C",
                                       "custom_variant_code": "OPTION_CUSTOM_CODE",
                                       "options": [
                                           {
                                               "name": "Color",
                                               "value": "Red"
                                           },
                                           {
                                               "name": "Size",
                                               "value": "M"
                                           }
                                       ],
                                       "display": "T",
                                       "selling": "F",
                                       "additional_amount": "0.00",
                                       "inventories": {
                                           "shop_no": 1,
                                           "variant_code": "P000000P000B",
                                           "quantity": 15,
                                           "use_inventory": "T",
                                           "important_inventory": "A",
                                           "inventory_control_type": "B",
                                           "display_soldout": "T",
                                           "safety_inventory": 7
                                       }
                                   }
                               ]
                           }
                       )
                   ],
                   parameters=[
                       OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH), ],
                   responses={200: ProductVariantSerializer()})
    def bulk_update(self, request, product_no):
        try:
            data = request.data['requests']

            if not isinstance(data, list) or not data:
                return base_response_error(
                    message='Requests expect to be a list of items', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        except Exception as ex:
            print("Error request format:", ex)
            return base_response_error(
                message='Invalid request format', status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        try:
            product_instance = Product.objects.only('no', 'ea_type', 'stat').get(no=product_no)
        except Exception as ex:
            print('Error input product_no:', ex)
            return base_response_error(
                message='Product not found. (parameter.product_no)', status=status.HTTP_404_NOT_FOUND)

        try:
            if product_instance.ea_type != "1":
                return base_response_error(
                    message='This product does not use inventory management.', status=status.HTTP_404_NOT_FOUND)

            serializer = ProductVariantBulkUpdateSerializer(data=data, many=True, context={'product_no': product_no})

            if not serializer.is_valid():
                for idx, errors in enumerate(serializer.errors):
                    if errors:
                        error = list(errors.values())[0][0]
                        if isinstance(error, list):
                            error = error[idx].replace("parameter.", f"parameter[{idx}].")
                            return base_response_error(
                                message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
                        if isinstance(error, dict):
                            error = error[list(error.keys())[0]]
                            error = error.replace("parameter.", f"parameter[{idx}].")
                            return base_response_error(
                                message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
                        error = error.replace("parameter.", f"parameter[{idx}].")
                        return base_response_error(
                            message=error, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

            barcodes = []

            for item in serializer.validated_data:
                item.pop('display', None)
                item.pop('add_price', None)
                # item.pop('selling', None)
                # item.pop('display', None)
                # stat = item.pop('stat', None)
                # if stat is not None:
                #     product_instance.stat = stat
                #     product_instance.save()
                self.get_queryset().filter(
                    pno=product_no, barcode=item['barcode']).update(**item)
                barcodes.append(item['barcode'])

            variants = self.get_queryset().only('barcode', 'opts', 'qty', 'safe_stock_qty', 'pno').filter(
                barcode__in=barcodes)

        except ObjectDoesNotExist:
            return base_response_error(
                message="product variant not found. (parameter.variant_code)", status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print(ex)
            return base_response_error(
                message='an error occur when trying to update a product option',
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        option_items = ProductOptionItem.objects.filter(pno=product_no).values('no', 'opno', 'iname', 'add_price')

        option_sets = ProductOptionSet.objects.filter(
            pno=product_no).values('no', 'name')

        option_set_mapping = {option['no']: option['name'] for option in option_sets}
        options = []
        for item in option_items:
            options.append({
                'no': item['no'],
                'name': option_set_mapping[item['opno']],
                'value': item['iname'],
                'add_price': item['add_price'],
            })

        options_mapping = {option.pop('no'): option for option in options}

        response_serializer = ProductVariantSerializer(variants, many=True, embed=['inventories'], context={
            'options_mapping': options_mapping, 'product_stat_mapping': product_instance.stat})

        return Response({'variants': response_serializer.data})

    @extend_schema(methods=['DELETE'], summary="Delete a product variant",
                   parameters=[
                       OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH),
                       OpenApiParameter(name='variant_code', type=str, location=OpenApiParameter.PATH),
                   ],
                   description="""You can delete certain items of the product.""",
                   responses={200: inline_serializer(name='DeleteProductVariantSerializer',
                                                     fields={'variant': DeleteProductVariantDataSerializer()}), })
    def destroy(self, request, product_no, variant_code):
        try:
            self.get_queryset().get(barcode=variant_code, pno=product_no).delete()
            return Response(
                {'variant': {'product_no': product_no, 'variant_code': variant_code}}, status=status.HTTP_200_OK)
        except ObjectDoesNotExist:
            return base_response_error(message='product variant not found', status=status.HTTP_404_NOT_FOUND)
        except Exception as ex:
            print('Error delete a product option:', ex)
            return base_response_error(
                message="an error occur when trying to delete a product variant",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
