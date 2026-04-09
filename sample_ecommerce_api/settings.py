import os
from pathlib import Path
from dotenv import load_dotenv
from decouple import config
from corsheaders.defaults import default_headers

load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.0/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-me-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='127.0.0.1,localhost').split(',')

# SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'drf_spectacular',
    'users.apps.UsersConfig',
    'products.apps.ProductsConfig',
    'categories.apps.CategoriesConfig',
    'orders.apps.OrdersConfig',
    'customers.apps.CustomersConfig',
    'points.apps.PointsConfig',
    'shipping.apps.ShippingConfig',
    'store.apps.StoreConfig',
    'benefits.apps.BenefitsConfig',
    'boards.apps.BoardsConfig',
    'oauth2_authentication.apps.Oauth2AuthenticationConfig',
    'rest_framework.authtoken',
    'oauth2_provider',
    'corsheaders',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'oauth2_provider.middleware.OAuth2TokenMiddleware',
    'users.user_middleware.HideAdminMiddleware',
    # 'sample_ecommerce_api.middleware.HeaderMiddleware',
    'sample_ecommerce_api.middleware.AppendSlashMiddleware',
    'sample_ecommerce_api.middleware.Custom404Middleware',
    'sample_ecommerce_api.middleware.Custom405Middleware'
]

# DJANGO_ENV = config('DJANGO_ENV', 'local')
# if DJANGO_ENV == 'production':
#     MIDDLEWARE.append('sample_ecommerce_api.middleware.EnforceHTTPSMiddleware')


AUTHENTICATION_BACKENDS = (
    'oauth2_provider.backends.OAuth2Backend',
    'django.contrib.auth.backends.ModelBackend'
)

CORS_ALLOWED_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
CORS_ORIGIN_WHITELIST = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', default='').split(',') if config('CSRF_TRUSTED_ORIGINS', default='') else []

CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_ORIGINS = True

CORS_ALLOW_HEADERS = (
    *default_headers,
    "x-access-token",
    "content-disposition"
    "*"
)

OAUTH2_PROVIDER = {
    "OIDC_ENABLED": False,
    "AUTHORIZATION_CODE_EXPIRE_SECONDS": 60,
    'ACCESS_TOKEN_EXPIRE_SECONDS': 7200,  # 2 hours (in seconds)
    'REFRESH_TOKEN_EXPIRE_SECONDS': 1209600,  # 2 weeks (in seconds)
    "SCOPES": {
        # "openid": "OpenID Connect scope",
        'read_product': 'Read access to products',
        'write_product': 'Write access to products',
        'read_user': 'Read access to users',
        'write_user': 'Write access to users',
        'read_order': 'Read access to orders',
        'write_order': 'Write access to orders',
        'read_category': 'Read access to categories',
        'write_category': 'Write access to categories',
        'read_mileage': 'Read access to mileages',
        'write_mileage': 'Write access to mileages',
        'read_customer': 'Read access to customers',
        'write_customer': 'Write access to customers',
        'read_delivery': 'Read access to delivery',
        'write_delivery': 'Write access to delivery',
        'read_store': 'Read access to the store',
        'write_store': 'Write access to the store',
        'read_promotion': 'Read access to promotion',
        'write_promotion': 'Write access to promotion',
        'read_community': 'Read access to community',
        'write_community': 'Write access to community',
    },
    "OAUTH2_VALIDATOR_CLASS": "oauth2_authentication.oauth2_validators.CustomOAuth2Validator",

    # Enable and configure RP-Initiated Logout
    "OIDC_RP_INITIATED_LOGOUT_ENABLED": True,
    "OIDC_RP_INITIATED_LOGOUT_ALWAYS_PROMPT": True,

    # 'ALLOWED_REDIRECT_URI_SCHEMES': ['http', 'https'],
    # 'GRANT_TYPES': [
    #     'authorization_code',
    #     'client_credentials',
    #     'password'
    # ]

    'RESOURCE_SERVER_INTROSPECTION_CREDENTIALS': (
        config('OAUTH2_RS_CLIENT_ID', default='rs_client_id'),
        config('OAUTH2_RS_CLIENT_SECRET', default='rs_client_secret'),
    ),
    "PKCE_REQUIRED": False
}

LOGIN_URL = '/admin/login/'
LOGOUT_URL = '/admin/logout/'

REST_FRAMEWORK = {
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'oauth2_provider.contrib.rest_framework.OAuth2Authentication',
        'oauth2_authentication.authentication.CustomBasicAuthentication'
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
}

ROOT_URLCONF = 'sample_ecommerce_api.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'sample_ecommerce_api.wsgi.application'

SPECTACULAR_SETTINGS = {
    'TITLE': 'Sample Ecommerce API',
    'DESCRIPTION': 'Welcome to the Sample Ecommerce API documentation',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'SCHEMA_PATH_PREFIX': r'/api/v1/',
    'SECURITY': [
        {
            'Bearer': [],
        }
    ],
    'EXTENSIONS': [
        'oauth2_authentication.BasicOauth2AuthenticationScheme',
    ],
    'TAGS': [
        {'name': 'Authentication'},

        {'name': 'Store'},

        {'name': 'Products'}, {'name': 'Products options'}, {'name': 'Products variants'},
        {'name': 'Products variants inventories'},

        {'name': 'Orders'}, {'name': 'Orders buyer'}, {'name': 'Orders items'}, {'name': 'Orders memos'},
        {'name': 'Orders payments'}, {'name': 'Orders receivers'},

        {'name': 'Shipments'}, {'name': 'Orders shipments'},

        {'name': 'Cancellation'}, {'name': 'Cancellationrequests'}, {'name': 'Orders cancellation'},

        {'name': 'Exchange'}, {'name': 'Exchangerequests'}, {'name': 'Orders exchange'},
        {'name': 'Orders exchangerequests'},

        {'name': 'Return'}, {'name': 'Returnrequests'}, {'name': 'Orders return'},

        {'name': 'Refunds'},
        # {'name': 'Orders refunds'},

        {'name': 'Customers'},

        {'name': 'Benefits'}, {'name': 'Coupons'},

        {'name': 'Categories'},

        {'name': 'Customersprivacy'},

        {'name': 'Credits'}, {'name': 'Points'},
    ],
}

# Database
# https://docs.djangoproject.com/en/5.0/ref/settings/#databases
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST'),
        'PORT': config('DB_PORT'),
        'OPTIONS': {
            'charset': 'utf8mb4',
        },
        # 'OPTIONS': {
        #     'charset': 'latin1',
        #     'use_unicode': True,
        # },
    },
}

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
        },
    },
    'filters': {
        'exclude_specific_logs': {
            '()': 'products.utils.utils.ExcludeSpecificLogsFilter',  # Adjust the path to your custom filter
        },
    },
    'loggers': {
        'django.db.backends': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
            'filters': ['exclude_specific_logs'],  # Apply the custom filter
        },
    },
}

AUTH_USER_MODEL = 'users.User'

OAUTH2_PROVIDER_APPLICATION_MODEL = 'oauth2_authentication.CustomApplication'
OAUTH2_PROVIDER_GRANT_MODEL = 'oauth2_authentication.CustomGrant'
OAUTH2_PROVIDER_REFRESH_TOKEN_MODEL = 'oauth2_authentication.CustomRefreshToken'
OAUTH2_PROVIDER_ACCESS_TOKEN_MODEL = 'oauth2_authentication.CustomAccessToken'
OAUTH2_PROVIDER_ID_TOKEN_MODEL = 'oauth2_authentication.CustomIDToken'

# Password validation
# https://docs.djangoproject.com/en/5.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# SIMPLE_JWT = {
#     'ACCESS_TOKEN_LIFETIME': timedelta(hours=2),
#     'REFRESH_TOKEN_LIFETIME': timedelta(days=14),
#     'ROTATE_REFRESH_TOKENS': False,
#     'BLACKLIST_AFTER_ROTATION': True,
#     'UPDATE_LAST_LOGIN': False,
#     'ALGORITHM': 'HS256',
#
#     'VERIFYING_KEY': None,
#     'AUDIENCE': None,
#     'ISSUER': None,
#
#     'AUTH_HEADER_TYPES': ('Bearer',),
#     'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
#     'USER_ID_FIELD': 'id',
#     'USER_ID_CLAIM': 'user_id',
#     'USER_AUTHENTICATION_RULE': 'rest_framework_simplejwt.authentication.default_user_authentication_rule',
#
#     'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
#     'TOKEN_TYPE_CLAIM': 'token_type',
#
#     'JTI_CLAIM': 'jti',
# }

# Internationalization
# https://docs.djangoproject.com/en/5.0/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Seoul'

USE_I18N = True
USE_L10N = True

LANGUAGES = [
    ('ko', 'Korean'),
    ('en', 'English'),
]

USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.0/howto/static-files/

STATIC_URL = 'static/'
# STATIC_ROOT = os.path.join(BASE_DIR, "static")

STATICFILES_DIRS = [
    BASE_DIR / 'static'
]


# Default primary key field type
# https://docs.djangoproject.com/en/5.0/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

BASE_URI = config('BASE_URI')
