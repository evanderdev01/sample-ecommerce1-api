from django.http import JsonResponse, HttpResponseNotFound


# from django.conf import settings


class HeaderMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method in ['POST', 'PUT', 'PATCH'] and request.headers.get('Content-Type') != 'application/json':
            return JsonResponse(data={
                'error': {
                    'code': 400,
                    'message': 'Content-Type is not application/json in the header'
                }
            }, status=400)

        response = self.get_response(request)

        return response


class AppendSlashMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.endswith('/'):
            request.path_info = f"{request.path}/"
        response = self.get_response(request)
        return response


# class EnforceHTTPSMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response
#
#     def __call__(self, request):
#         forwarded_proto = request.META.get(settings.SECURE_PROXY_SSL_HEADER[0])
#         if forwarded_proto != settings.SECURE_PROXY_SSL_HEADER[1]:
#             return JsonResponse(data={
#                 'error': {
#                     'code': 403,
#                     'message': 'HTTP requests are not allowed. Please use HTTPS.'
#                 }
#             }, status=403)
#             # return HttpResponseForbidden("HTTP requests are not allowed. Please use HTTPS.")
#         response = self.get_response(request)
#         return response


class Custom404Middleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if isinstance(response, HttpResponseNotFound):
            # Customize the response if it's a 404 error
            return JsonResponse({
                'error': {
                    'code': 404,
                    'message': 'The requested resource was not found.'}
            }, status=404)
        return response


class Custom405Middleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code == 405:
            # return JsonResponse({
            #     'error': {
            #         'code': 405,
            #         'message': 'This endpoint does not support the method used. Please verify your request.'}
            # }, status=405)

            # Cafe24 doesn't have method 405, change to 404
            return JsonResponse({
                'error': {
                    'code': 404,
                    'message': 'The requested resource was not found.'}
            }, status=404)
        return response
