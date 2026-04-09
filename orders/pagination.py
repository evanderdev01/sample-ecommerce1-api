from rest_framework.pagination import LimitOffsetPagination


class OrderPaginator(LimitOffsetPagination):
    default_limit = 10
    default_offset = 0

    def get_paginated_response_schema(self, schema):
        return {
            'type': 'object',
            'properties': {
                'orders': schema
            }
        }


class OrderMemoPaginator(LimitOffsetPagination):
    default_limit = 10
    default_offset = 0

    def get_paginated_response_schema(self, schema):
        return {
            'type': 'object',
            'properties': {
                'memos': schema
            }
        }
