from rest_framework.pagination import LimitOffsetPagination


class ProductPaginator(LimitOffsetPagination):
    default_limit = 10
    default_offset = 0

    def paginate_queryset(self, queryset, request, view=None):
        since_product_no = request.query_params.get('since_product_no')
        if since_product_no:
            queryset = queryset.filter(no__gte=since_product_no)

        return super().paginate_queryset(queryset, request, view)

    def get_paginated_response_schema(self, schema):
        return {
            'type': 'object',
            'properties': {
                'products': schema
            }
        }
