from rest_framework.pagination import LimitOffsetPagination


class PointPaginator(LimitOffsetPagination):
    default_limit = 10
    default_offset = 0

    def get_paginated_response_schema(self, schema):
        return {
            'type': 'object',
            'properties': {
                'points': schema
            }
        }


class CreditPaginator(LimitOffsetPagination):
    default_limit = 10
    default_offset = 0

    def get_paginated_response_schema(self, schema):
        return {
            'type': 'object',
            'properties': {
                'credits': schema
            }
        }
