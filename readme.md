# Sample Ecommerce API Sample

A sample e-commerce API built using Django and Django REST Framework.

## Prerequisites

Before you begin, make sure you have the following installed:

- [Python](https://www.python.org/) (version 3.6 or higher)
- [Git](https://git-scm.com/)

## Getting Started

### Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/sample-ecommerce-api.git
```

### Create and Activate a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate

venv\Scripts\activate(if window)
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Setup .env

```bash
cp -r ./.env.sample ./.env

(or copy sample_ecommerce_api\.env.sample .env)
```

### Migrate django users and sessions table

```bash
python manage.py migrate

```

### Create Test API user

```bash
python manage.py adduser {email} {mallid} {password}

(or run api /api/v1/register/ to create API account)

```

### Run the Application

```bash
nohup python manage.py runserver 0.0.0.0:8001 &
```

### Source tree

```bash
📦sample-ecommerce
 ┣ 📂benefits
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂models
 ┃ ┃ ┣ 📜benefits_models.py
 ┃ ┃ ┣ 📜coupons_models.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂serializers
 ┃ ┃ ┣ 📜benefits_serializers.py
 ┃ ┃ ┣ 📜coupons_serializers.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂utils
 ┃ ┃ ┗ 📜utils.py
 ┃ ┣ 📂views
 ┃ ┃ ┣ 📜benefits_views.py
 ┃ ┃ ┣ 📜coupons_views.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜pagination.py
 ┃ ┣ 📜tests.py
 ┃ ┗ 📜__init__.py
 ┣ 📂boards
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂utils
 ┃ ┃ ┗ 📜utils.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜models.py
 ┃ ┣ 📜serializers.py
 ┃ ┣ 📜tests.py
 ┃ ┣ 📜views.py
 ┃ ┗ 📜__init__.py
 ┣ 📂categories
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂utils
 ┃ ┃ ┗ 📜utils.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜models.py
 ┃ ┣ 📜pagination.py
 ┃ ┣ 📜serializers.py
 ┃ ┣ 📜tests.py
 ┃ ┣ 📜views.py
 ┃ ┗ 📜__init__.py
 ┣ 📂community
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂models
 ┃ ┣ 📂serializers
 ┃ ┣ 📂views
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜models.py
 ┃ ┣ 📜tests.py
 ┃ ┣ 📜views.py
 ┃ ┗ 📜__init__.py
 ┣ 📂customers
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂serializers
 ┃ ┃ ┣ 📜customers_privacy_serializers.py
 ┃ ┃ ┣ 📜customers_serializers.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂utils
 ┃ ┃ ┗ 📜utils.py
 ┃ ┣ 📂views
 ┃ ┃ ┣ 📜customers_privacy_views.py
 ┃ ┃ ┣ 📜customers_views.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜models.py
 ┃ ┣ 📜pagination.py
 ┃ ┣ 📜tests.py
 ┃ ┗ 📜__init__.py
 ┣ 📂oauth2_authentication
 ┃ ┣ 📂migrations
 ┃ ┃ ┣ 📜0001_initial.py
 ┃ ┃ ┣ 📜0002_initial.py
 ┃ ┃ ┣ 📜0003_alter_customapplication_scope.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂templates
 ┃ ┃ ┣ 📂admin
 ┃ ┃ ┃ ┗ 📜custom_base_site.html
 ┃ ┃ ┣ 📂oauth2_provider
 ┃ ┃ ┃ ┣ 📜application_detail.html
 ┃ ┃ ┃ ┣ 📜application_form.html
 ┃ ┃ ┃ ┣ 📜application_list.html
 ┃ ┃ ┃ ┣ 📜application_registration_form.html
 ┃ ┃ ┃ ┗ 📜base.html
 ┃ ┃ ┗ 📂spectacular
 ┃ ┃ ┃ ┣ 📜redoc.html
 ┃ ┃ ┃ ┗ 📜swagger-ui.html
 ┃ ┣ 📂utils
 ┃ ┃ ┗ 📜utils.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜authentication.py
 ┃ ┣ 📜forms.py
 ┃ ┣ 📜models.py
 ┃ ┣ 📜oauth2_validators.py
 ┃ ┣ 📜schema.py
 ┃ ┣ 📜serializers.py
 ┃ ┣ 📜tests.py
 ┃ ┣ 📜views.py
 ┃ ┗ 📜__init__.py
 ┣ 📂orders
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂models
 ┃ ┃ ┣ 📜orders_memos_models.py
 ┃ ┃ ┣ 📜orders_models.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂serializers
 ┃ ┃ ┣ 📜cancellation_serializers.py
 ┃ ┃ ┣ 📜exchange_serializers.py
 ┃ ┃ ┣ 📜orders_buyer_serializers.py
 ┃ ┃ ┣ 📜orders_items_serializers.py
 ┃ ┃ ┣ 📜orders_memo_serializers.py
 ┃ ┃ ┣ 📜orders_payment_serializers.py
 ┃ ┃ ┣ 📜orders_receivers_serializers.py
 ┃ ┃ ┣ 📜orders_serializers.py
 ┃ ┃ ┣ 📜orders_shipments_serializers.py
 ┃ ┃ ┣ 📜order_products_add_serializers.py
 ┃ ┃ ┣ 📜refund_serializers.py
 ┃ ┃ ┣ 📜return_serializers.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂utils
 ┃ ┃ ┣ 📜constant.py
 ┃ ┃ ┗ 📜utils.py
 ┃ ┣ 📂views
 ┃ ┃ ┣ 📜cancellation_requests_views.py
 ┃ ┃ ┣ 📜cancellation_views.py
 ┃ ┃ ┣ 📜exchange_requests_views.py
 ┃ ┃ ┣ 📜exchange_views.py
 ┃ ┃ ┣ 📜orders_buyer_views.py
 ┃ ┃ ┣ 📜orders_cancellation_views.py
 ┃ ┃ ┣ 📜orders_exchange_requests_views.py
 ┃ ┃ ┣ 📜orders_exchange_views.py
 ┃ ┃ ┣ 📜orders_items_views.py
 ┃ ┃ ┣ 📜orders_memo_views.py
 ┃ ┃ ┣ 📜orders_payment_views.py
 ┃ ┃ ┣ 📜orders_receivers_views.py
 ┃ ┃ ┣ 📜orders_return_views.py
 ┃ ┃ ┣ 📜orders_shipments_views.py
 ┃ ┃ ┣ 📜orders_views.py
 ┃ ┃ ┣ 📜refund_views.py
 ┃ ┃ ┣ 📜return_requests_views.py
 ┃ ┃ ┣ 📜return_views.py
 ┃ ┃ ┣ 📜shipments_views.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜pagination.py
 ┃ ┣ 📜tests.py
 ┃ ┗ 📜__init__.py
 ┣ 📂points
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂models
 ┃ ┃ ┣ 📜credits_models.py
 ┃ ┃ ┣ 📜points_models.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂serializers
 ┃ ┃ ┣ 📜credits_serializers.py
 ┃ ┃ ┣ 📜points_serializers.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂utils
 ┃ ┃ ┣ 📜constant.py
 ┃ ┃ ┗ 📜utils.py
 ┃ ┣ 📂views
 ┃ ┃ ┣ 📜credits_views.py
 ┃ ┃ ┣ 📜points_views.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜pagination.py
 ┃ ┣ 📜tests.py
 ┃ ┗ 📜__init__.py
 ┣ 📂products
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂models
 ┃ ┃ ┣ 📜products_filed_models.py
 ┃ ┃ ┣ 📜products_models.py
 ┃ ┃ ┣ 📜products_options_models.py
 ┃ ┃ ┣ 📜products_variants_models.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂pagination
 ┃ ┃ ┣ 📜products_pagination.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂serializers
 ┃ ┃ ┣ 📜products_options_serializers.py
 ┃ ┃ ┣ 📜products_serializers.py
 ┃ ┃ ┣ 📜products_variants_inventories_serializers.py
 ┃ ┃ ┣ 📜products_variants_serializers.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂utils
 ┃ ┃ ┣ 📜constant.py
 ┃ ┃ ┗ 📜utils.py
 ┃ ┣ 📂views
 ┃ ┃ ┣ 📜products_options_views.py
 ┃ ┃ ┣ 📜products_variants_inventories_views.py
 ┃ ┃ ┣ 📜products_variants_views.py
 ┃ ┃ ┣ 📜products_views.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜tests.py
 ┃ ┗ 📜__init__.py
 ┣ 📂shipping
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜models.py
 ┃ ┣ 📜serializers.py
 ┃ ┣ 📜tests.py
 ┃ ┣ 📜views.py
 ┃ ┗ 📜__init__.py
 ┣ 📂store
 ┃ ┣ 📂migrations
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜models.py
 ┃ ┣ 📜serializers.py
 ┃ ┣ 📜tests.py
 ┃ ┣ 📜views.py
 ┃ ┗ 📜__init__.py
 ┣ 📂users
 ┃ ┣ 📂management
 ┃ ┃ ┗ 📂commands
 ┃ ┃ ┃ ┗ 📜adduser.py
 ┃ ┣ 📂migrations
 ┃ ┃ ┣ 📜0001_initial.py
 ┃ ┃ ┗ 📜__init__.py
 ┃ ┣ 📂templates
 ┃ ┃ ┗ 📂registration
 ┃ ┃ ┃ ┗ 📜login.html
 ┃ ┣ 📜admin.py
 ┃ ┣ 📜apps.py
 ┃ ┣ 📜forms.py
 ┃ ┣ 📜models.py
 ┃ ┣ 📜serializers.py
 ┃ ┣ 📜user_middleware.py
 ┃ ┣ 📜views.py
 ┃ ┗ 📜__init__.py
 ┣ 📂utils
 ┃ ┣ 📜base_serializer.py
 ┃ ┣ 📜custom_vaildation_error.py
 ┃ ┗ 📜__init__.py
```
