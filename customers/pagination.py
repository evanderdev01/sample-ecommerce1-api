from rest_framework.pagination import LimitOffsetPagination


class CustomerPrivacyPaginator(LimitOffsetPagination):
    default_limit = 10
    default_offset = 0

    def get_paginated_response_schema(self, schema):
        return {
            'type': 'object',
            'properties': {
                'customers': schema
            }
        }


class CustomerPaginator(LimitOffsetPagination):
    default_limit = None
    default_offset = None

    def get_schema_fields(self, view):
        return []

    def get_paginated_response_schema(self, schema):
        return {
            'type': 'object',
            'properties': {
                'customers': schema
            }
        }
