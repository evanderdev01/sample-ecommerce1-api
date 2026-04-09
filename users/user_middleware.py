from django.http import HttpResponseRedirect
from django.urls import reverse


class HideAdminMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == '/admin/' or request.path == '/accounts/profile/':
            return HttpResponseRedirect(reverse('oauth2_provider:list'))
        return self.get_response(request)
