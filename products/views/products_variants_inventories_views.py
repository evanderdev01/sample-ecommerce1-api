from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, mixins
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer
from products.models.products_models import Product, WmConfig
from products.models.products_options_models import ProductOptionSet, ProductOptionItem
from products.models.products_variants_models import ErpComplexOption
from products.serializers.products_variants_inventories_serializers import ProductInventorySerializer, \
    ProductInventoryUpdateSerializer
from oauth2_provider.contrib.rest_framework import OAuth2Authentication, TokenMatchesOASRequirements

from sample_ecommerce_api.utils import base_response_error


@extend_schema(tags=['Products variants inventories'])
class ProductInventoryViewSet(mixins.RetrieveModelMixin, mixins.UpdateModelMixin, GenericViewSet):
    queryset = ErpComplexOption.objects.all()
    serializer_class = ProductInventorySerializer
    pagination_class = None
    authentication_classes = [OAuth2Authentication]
    permission_classes = [TokenMatchesOASRequirements]
    required_alternate_scopes = {
        "GET": [["read_product"]],
        "PUT": [["write_product"]],
    }

    lookup_field = 'variant_code'

    def get_variant_code(self, product, variant_code):
        if product.ea_type == 1:
            try:
                erp_option = ErpComplexOption.objects.get(pno=product.no, barcode=variant_code)
                if erp_option.barcode == variant_code:
                    return variant_code            
            except ErpComplexOption.DoesNotExist:
                return None
        else:
            option_sets = ProductOptionSet.objects.filter(pno=product.no)
            if option_sets.exists():
                option_items = ProductOptionItem.objects.filter(opno__in=option_sets.values_list('no', flat=True))
                option_numbers = [str(item.no) for item in option_items]
                return f"{product.no}_{'_'.join(option_numbers)}"
            else:
                return str(product.no)

    def get_object(self):
        product_no = self.kwargs.get('product_no')
        variant_code = self.kwargs.get('variant_code')
        try:
            product = Product.objects.get(no=product_no)
        except Product.DoesNotExist:
            raise NotFound({"error": {"code": 404, "message": "[product_no] is not found. (parameter.product_no)"}})

        try:
            if product.ea_type == '1':
                erp_option = ErpComplexOption.objects.get(pno=product_no, barcode=variant_code)
                if erp_option.barcode == variant_code:
                    return erp_option
                else:
                    raise ErpComplexOption.DoesNotExist
            else:
                # option_sets = ProductOptionSet.objects.filter(pno=product.no)
                # if option_sets.exists():
                #     option_items = ProductOptionItem.objects.filter(opno__in=option_sets.values_list('no', flat=True))
                #     for item in option_items:
                #         generated_variant_code = f"{product.no}_{item.no}"
                #         if generated_variant_code == variant_code:
                #             return ErpComplexOption.objects.get(pno=product_no, complex_no=item.no)
                raise NotFound({"error": {"code": 404, "message": "This product does not use inventory management."}})
        except ErpComplexOption.DoesNotExist:
            raise NotFound({"error": {"code": 404, "message": "Product variant not found. (parameter.variant_code)"}})

    @extend_schema(
        operation_id="retrieve_inventory_details_of_a_product_variant",
        methods=['GET'],
        summary="Retrieve inventory details of a product variant",
        description="You can check the inventory of items in the product.",
        parameters=[
            OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH),
            OpenApiParameter(name='variant_code', type=str, location=OpenApiParameter.PATH),
        ],
        responses=inline_serializer(name='ProductInventoryRetrieveResponseSerializer', fields={
            "inventory": ProductInventorySerializer()
        })
    )
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, context={'variant_code': self.kwargs.get('variant_code')})
        return Response({"inventory": serializer.data})
    
    @extend_schema(
        operation_id="update_inventory_details_of_a_product_variant",
        methods=['PUT'],
        summary="Update inventory details of a product variant",
        description="You can update the inventory details of a product variant.",
        parameters=[
            OpenApiParameter(name='product_no', type=int, location=OpenApiParameter.PATH),
            OpenApiParameter(name='variant_code', type=str, location=OpenApiParameter.PATH),
        ],
        request=inline_serializer(
            name="ProductInventoryUpdateRequestSerializer",
            fields={
                "shop_no": serializers.IntegerField(required=False, default=1, help_text="Shop number"),
                "request": ProductInventoryUpdateSerializer()
            }),
        responses=inline_serializer(name='ProductInventoryUpdateResponseSerializer', fields={
            "inventory": ProductInventorySerializer()
        })
    )
    def update(self, request, *args, **kwargs):
        # partial = kwargs.pop('partial', False)
        instance = self.get_object()
        data = request.data.get('request', None)
        if not data or not isinstance(data, dict):
            raise ValidationError({"error": {"code": 422, "message": "Invalid request format."}})
    
        serializer = ProductInventoryUpdateSerializer(instance, data=data, partial=True)

        if not serializer.is_valid():
            return base_response_error(
                message=list(serializer.errors.values())[0][0], status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        self.perform_update(serializer)
        important_inventory = serializer.validated_data.get('inventory_control_type', None)
        if important_inventory == 'A':
            WmConfig.objects.filter(name='erp_timing').update(value="1")
        if important_inventory == 'B':
            WmConfig.objects.filter(name='erp_timing').update(value="2")

        response_serializer = self.get_serializer(instance)

        return Response({"inventory": response_serializer.data})