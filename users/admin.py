from django.contrib import admin
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse_lazy

from users.forms import CustomAdminAuthenticationForm


class CustomAdminSite(admin.AdminSite):
    site_header = 'OAuth Applications'
    site_title = 'OAuth Applications'


custom_admin_site = CustomAdminSite(name='custom_admin')


class CustomLoginView(LoginView):
    authentication_form = CustomAdminAuthenticationForm

    def dispatch(self, request, *args, **kwargs):
        """Redirect authenticated users to the dashboard."""
        if request.user.is_authenticated:
            return redirect(reverse_lazy('oauth2_provider:list'))
        return super().dispatch(request, *args, **kwargs)

    # def get_success_url(self):
    #     return reverse_lazy('oauth2_provider:list')
