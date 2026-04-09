from django import forms
from oauth2_provider.models import get_application_model
import re

# Get the Application model from oauth2_provider
Application = get_application_model()


class CustomOAuth2ApplicationUpdateForm(forms.ModelForm):
    # Define the scope field as a multiple choice field with checkboxes
    scope = forms.MultipleChoiceField(
        choices=[
            ('read_product', 'Read product'), ('write_product', 'Write product'), ('read_user', 'Read user'),
            ('write_user', 'Write user'), ('read_category', 'Read category'), ('write_category', 'Write category'),
            ('read_order', 'Read order'), ('write_order', 'Write order'), ('read_mileage', 'Read mileage'),
            ('write_mileage', 'Write mileage'), ('read_customer', 'Read customer'),
            ('write_customer', 'Write customer'), ('read_delivery', 'Read delivery'),
            ('write_delivery', 'Write delivery'), ('read_store', 'Read store'), ('write_store', 'Write store'),
            ('read_promotion', 'Read promotion'), ('write_promotion', 'Write promotion'),
            ('read_community', 'Read community'), ('write_community', 'Write community')],
        widget=forms.CheckboxSelectMultiple,
        required=True
    )

    class Meta:
        model = Application
        fields = ['name', 'app_uri', 'client_id', 'plain_client_secret', 'client_type', 'authorization_grant_type',
                  'redirect_uris', 'scope']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'app_uri': forms.Textarea(attrs={'class': 'form-control', 'cols': 70, 'rows': 8, 'style': 'resize: none'}),
            'client_id': forms.Textarea(attrs={'class': 'form-control', 'cols': 70, 'rows': 2,
                                               'style': 'resize: none', 'readonly': True}),
            'plain_client_secret': forms.Textarea(attrs={'class': 'form-control', 'cols': 70, 'rows': 6,
                                                         'style': 'resize: none',  'readonly': True}),
            'client_type': forms.Select(attrs={'class': 'form-control'}),
            'authorization_grant_type': forms.Select(attrs={'class': 'form-control'}),
            'redirect_uris': forms.Textarea(attrs={'class': 'form-control', 'cols': 70, 'rows': 8,
                                                   'style': 'resize: none'
                                                   }),
            'scope': forms.MultipleChoiceField(

                choices=[
                    ('read_product', 'Read product'), ('write_product', 'Write product'), ('read_user', 'Read user'),
                    ('write_user', 'Write user'), ('read_category', 'Read category'),
                    ('write_category', 'Write category'), ('read_order', 'Read order'), ('write_order', 'Write order'),
                    ('read_mileage', 'Read mileage'), ('write_mileage', 'Write mileage'),
                    ('read_customer', 'Read customer'), ('write_customer', 'Write customer'),
                    ('read_delivery', 'Read delivery'), ('write_delivery', 'Write delivery'),
                    ('read_store', 'Read store'), ('write_store', 'Write store'), ('read_promotion', 'Read promotion'),
                    ('write_promotion', 'Write promotion'), ('read_community', 'Read community'),
                    ('write_community', 'Write community')],
                widget=forms.CheckboxSelectMultiple,
                required=True
            ),
            'algorithm': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_app_uri(self):
        app_uri = self.cleaned_data.get('app_uri')
        if not app_uri:
            return app_uri
        pattern = r"^(https?|ftp):\/\/[^\s/$.?#].[^\s]*$"
        if not bool(re.match(pattern, app_uri)):
            raise forms.ValidationError('Enter a valid App URL.')

        return app_uri


class CustomOAuth2ApplicationRegisterForm(forms.ModelForm):
    # Define the scope field as a multiple choice field with checkboxes
    scope = forms.MultipleChoiceField(
        choices=[
            ('read_product', 'Read product'), ('write_product', 'Write product'), ('read_user', 'Read user'),
            ('write_user', 'Write user'), ('read_category', 'Read category'), ('write_category', 'Write category'),
            ('read_order', 'Read order'), ('write_order', 'Write order'), ('read_mileage', 'Read mileage'),
            ('write_mileage', 'Write mileage'), ('read_customer', 'Read customer'),
            ('write_customer', 'Write customer'), ('read_delivery', 'Read delivery'),
            ('write_delivery', 'Write delivery'), ('read_store', 'Read store'), ('write_store', 'Write store'),
            ('read_promotion', 'Read promotion'), ('write_promotion', 'Write promotion'),
            ('read_community', 'Read community'), ('write_community', 'Write community')],
        widget=forms.CheckboxSelectMultiple,
        help_text='register',
        required=True
    )

    class Meta:
        model = Application
        fields = ['name', 'app_uri', 'client_id', 'client_secret', 'client_type', 'authorization_grant_type',
                  'redirect_uris', 'scope']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'app_uri': forms.Textarea(attrs={'class': 'form-control', 'cols': 70, 'rows': 8, 'style': 'resize: none'}),
            'client_id': forms.Textarea(attrs={'class': 'form-control',  'cols': 70, 'rows': 2,
                                               'style': 'resize: none', 'readonly': True}),
            'client_secret': forms.Textarea(attrs={'class': 'form-control', 'cols': 70, 'rows': 6,
                                                   'style': 'resize: none',  'readonly': True}),
            'client_type': forms.Select(attrs={'class': 'form-control'}),
            'authorization_grant_type': forms.Select(attrs={'class': 'form-control'}),
            'redirect_uris': forms.Textarea(attrs={'class': 'form-control', 'cols': 70, 'rows': 8,
                                                   'style': 'resize: none'
                                                   }),
            'scope': forms.MultipleChoiceField(
                choices=[
                    ('read_product', 'Read product'), ('write_product', 'Write product'), ('read_user', 'Read user'),
                    ('write_user', 'Write user'), ('read_category', 'Read category'),
                    ('write_category', 'Write category'), ('read_order', 'Read order'), ('write_order', 'Write order'),
                    ('read_mileage', 'Read mileage'), ('write_mileage', 'Write mileage'),
                    ('read_customer', 'Read customer'), ('write_customer', 'Write customer'),
                    ('read_delivery', 'Read delivery'), ('write_delivery', 'Write delivery'),
                    ('read_store', 'Read store'), ('write_store', 'Write store'), ('read_promotion', 'Read promotion'),
                    ('write_promotion', 'Write promotion'), ('read_community', 'Read community'),
                    ('write_community', 'Write community')],
                widget=forms.CheckboxSelectMultiple,
                help_text='register',
                required=True
            ),
            'algorithm': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_app_uri(self):
        app_uri = self.cleaned_data.get('app_uri')
        if not app_uri:
            return app_uri
        pattern = r"^(https?|ftp):\/\/[^\s/$.?#].[^\s]*$"
        if not bool(re.match(pattern, app_uri)):
            raise forms.ValidationError('Enter a valid App URL.')

        return app_uri
