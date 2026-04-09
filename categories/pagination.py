from rest_framework.pagination import LimitOffsetPagination


class CategoryPaginator(LimitOffsetPagination):
    default_limit = 10
    default_offset = 0

    def get_paginated_response_schema(self, schema):
        return {
            'type': 'object',
            'properties': {
                'categories': schema
            }
        }
