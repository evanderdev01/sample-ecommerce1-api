from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import FormView

from .forms import CustomUserCreationForm


class RegisterView(FormView):
    template_name = 'registration/register.html'
    form_class = CustomUserCreationForm

    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'You have successfully registered.')
        return redirect(reverse_lazy('admin-login'))

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('oauth2_provider:list')
        return super().get(request, *args, **kwargs)