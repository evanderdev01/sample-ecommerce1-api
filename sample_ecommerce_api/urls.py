from django.urls import path, include, re_path
from django.views.generic import TemplateView
from rest_framework import routers
from drf_spectacular.views import SpectacularAPIView

from benefits.views.benefits_views import BenefitViewSet
from benefits.views.coupons_views import CouponViewSet
from customers.views.customers_privacy_views import CustomerPrivacyViewSet
from customers.views.customers_views import CustomerViewSet
from oauth2_authentication.views import (
    Oauth2ApplicationRegistration, Oauth2ApplicationUpdate, CustomTokenView, OAuthViewSet, OAuthTokenViewSet
)
from orders.views.cancellation_requests_views import CancellationRequestViewSet
from orders.views.exchange_views import ExchangeViewSet
from orders.views.exchange_requests_views import ExchangeRequestViewSet
from orders.views.refund_views import RefundViewSet
from orders.views.return_views import ReturnViewSet
from orders.views.return_requests_views import ReturnRequestViewSet
from orders.views.shipments_views import ShipmentsViewSet
from orders.views.orders_buyer_views import OrderBuyerViewSet
from orders.views.orders_items_views import OrderItemViewSet
from orders.views.orders_memos_views import OrderMemoViewSet
from orders.views.orders_payments_views import OrderPaymentViewSet
from orders.views.orders_receivers_views import OrderReceiverViewSet
from orders.views.orders_shipments_views import OrderShipmentViewSet
from orders.views.orders_views import OrderViewSet
from orders.views.orders_cancellation_views import OrderCancellationViewSet
from orders.views.orders_exchange_views import OrderExchangeViewSet
from orders.views.orders_exchange_requests_views import OrderExchangeRequestViewSet
from orders.views.cancellation_views import CancellationViewSet
from orders.views.orders_return_views import OrderReturnViewSet
from points.views.credits_views import CreditViewSet

from products.views.products_variants_views import ProductVariantViewSet
from products.views.products_views import ProductViewSet
from products.views.products_options_views import ProductOptionViewSet
from products.views.products_variants_inventories_views import ProductInventoryViewSet
from categories.views import CategoryViewSet
from store.views import StoreViewSet
from users.admin import custom_admin_site, CustomLoginView
from points.views.points_views import PointViewSet


import oauth2_provider.views as oauth2_views

from users.views import RegisterView

urlpatterns = []

# automatically generated paths
router = routers.DefaultRouter()
router.register(prefix=r'products', viewset=ProductViewSet, basename='products')
# router.register(prefix=r'products/(?P<product_no>[^/.]+)/options', viewset=ProductOptionViewSet,
#                 basename='product-options')
router.register(prefix=r'categories', viewset=CategoryViewSet, basename='categories')
router.register(prefix=r'orders', viewset=OrderViewSet, basename='orders')
# router.register(prefix=r'orders/(?P<order_id>[^/.]+)/items', viewset=OrderItemViewSet, basename='order-item')
router.register(prefix=r'orders/(?P<order_id>[^/.]+)/buyer', viewset=OrderBuyerViewSet, basename='order-buyer')
# router.register(prefix=r'orders/(?P<order_id>[^/.]+)/shipments',
#                 viewset=OrderShipmentViewSet, basename='order-shipment')

router.register(prefix=r'points', viewset=PointViewSet, basename='points')
router.register(prefix=r'credits', viewset=CreditViewSet, basename='credits')
router.register(prefix=r'customers', viewset=CustomerViewSet, basename='customers')
# router.register(prefix=r'shipping', viewset=ShippingViewSet, basename='shipping')
router.register(prefix=r'benefits', viewset=BenefitViewSet, basename='benefits')
router.register(prefix=r'coupons', viewset=CouponViewSet, basename='coupons')
router.register(prefix=r'oauth', viewset=OAuthViewSet, basename='oauth')
router.register(prefix=r'oauth', viewset=OAuthTokenViewSet, basename='oauth')

# OAuth2 provider endpoints
oauth2_endpoint_views = [
    path('authorize/', oauth2_views.AuthorizationView.as_view(), name="authorize"),
    path('token/', CustomTokenView.as_view(), name="token"),
    path('revoke-token/', oauth2_views.RevokeTokenView.as_view(), name="revoke-token"),
]

# if settings.DEBUG:
# OAuth2 Application Management endpoints
oauth2_endpoint_views += [
    path('applications/', oauth2_views.ApplicationList.as_view(), name="list"),
    path('applications/register/', Oauth2ApplicationRegistration.as_view(), name="register"),
    path('applications/<pk>/', oauth2_views.ApplicationDetail.as_view(), name="detail"),
    path('applications/<pk>/delete/', oauth2_views.ApplicationDelete.as_view(), name="delete"),
    path('applications/<pk>/update/', Oauth2ApplicationUpdate.as_view(), name="update"),
]

# OAuth2 Token Management endpoints
oauth2_endpoint_views += [
    path('authorized-tokens/', oauth2_views.AuthorizedTokensListView.as_view(), name="authorized-token-list"),
    path('authorized-tokens/<pk>/delete/', oauth2_views.AuthorizedTokenDeleteView.as_view(),
         name="authorized-token-delete"),
]


urlpatterns += [
    # Django admin
    path('admin/login/', CustomLoginView.as_view(), name='admin-login'),
    path('admin/register/', RegisterView.as_view(), name='admin-register'),
    path('admin/', custom_admin_site.urls),

    path('o/', include((oauth2_endpoint_views, 'oauth2_provider'), namespace='oauth2_provider')),

    # Store
    path("api/v1/admin/store/", StoreViewSet.as_view({'get': 'retrieve_store'}), name='retrieve-store'),

    # Customer
    path('api/v1/admin/customers/', CustomerViewSet.as_view({'get': 'list'}), name='customer-list'),
    path('api/v1/admin/customers/<str:member_id>/',
         CustomerViewSet.as_view({'delete': 'destroy'}), name='customer-destroy'),
    re_path(r'^api/v1/admin/customers/(?P<member_id>[\w\.\+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)/$',
            CustomerViewSet.as_view({'delete': 'destroy'}), name='customer-destroy-regex'),

    # Customer privacy
    path('api/v1/admin/customersprivacy/count/',
         CustomerPrivacyViewSet.as_view({'get': 'count'}), name='customer-privacy-count'),
    path('api/v1/admin/customersprivacy/',
         CustomerPrivacyViewSet.as_view({'get': 'list'}), name='customer-privacy-list'),

    path('api/v1/admin/customersprivacy/<str:member_id>/',
         CustomerPrivacyViewSet.as_view({'get': 'retrieve', 'put': 'update'}), name='customer-privacy-detail'),
    re_path(r'^api/v1/admin/customersprivacy/(?P<member_id>[\w\.\+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)/$',
            CustomerPrivacyViewSet.as_view({'get': 'retrieve', 'put': 'update'}), name='customer-privacy-detail-regex'),

    # Order
    path("api/v1/admin/orders/", OrderViewSet.as_view({'get': 'list_orders', 'put': 'bulk_update'})),

    # Order items
    path("api/v1/admin/orders/<str:order_id>/items/", OrderItemViewSet.as_view({'get': 'list_items'})),
    path("api/v1/admin/orders/<str:order_id>/items/<str:order_item_code>/",
         OrderItemViewSet.as_view({'put': 'update'})),

    # Order memos
    path("api/v1/admin/orders/memos/", OrderMemoViewSet.as_view({'get': 'list_admin_memos'})),
    path("api/v1/admin/orders/<str:order_id>/memos/",
         OrderMemoViewSet.as_view({'get': 'list_memos', 'post': 'create'})),
    path("api/v1/admin/orders/<str:order_id>/memos/<int:memo_no>/",
         OrderMemoViewSet.as_view({'put': 'update', 'delete': 'destroy'})),

    # Order buyers
    path("api/v1/admin/orders/<str:order_id>/buyer/", OrderBuyerViewSet.as_view({'get': 'retrieve_buyer'})),

    # Order payments
    path("api/v1/admin/orders/<str:order_id>/payments/", OrderPaymentViewSet.as_view({'put': 'update'})),

    # Add router path
    path("api/v1/admin/", include(router.urls)),
    path('api/v1/admin/orders/<str:order_id>/receivers/', OrderReceiverViewSet.as_view(
        {'put': 'update_recipients', 'get': 'list_receivers'})),
    path('api/v1/admin/orders/<str:order_id>/receivers/<str:shipping_code>/', OrderReceiverViewSet.as_view(
        {'put': 'update_shipping'})),

    # Product variants
    path('api/v1/admin/products/<int:product_no>/variants/',
         ProductVariantViewSet.as_view({'get': 'list_variants', 'put': 'bulk_update'})),

    path('api/v1/admin/products/<int:product_no>/variants/<str:variant_code>/',
         ProductVariantViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # Product Inventory
    path('api/v1/admin/products/<str:product_no>/variants/<str:variant_code>/inventories/',
         ProductInventoryViewSet.as_view({'get': 'retrieve', 'put': 'update'}), name='inventory-detail'),

    # Product options
    path("api/v1/admin/products/<int:product_no>/options/",
         ProductOptionViewSet.as_view({'get': 'list_options', 'post': 'create', 'put': 'put', 'delete': 'delete'})),


    # Order buyer
    path("api/v1/admin/orders/<str:order_id>/buyer/", OrderBuyerViewSet.as_view({'put': 'put'})),

    # Order cancellation
    path('api/v1/admin/orders/<str:order_id>/cancellation/', OrderCancellationViewSet.as_view({'post': 'create'})),
    path('api/v1/admin/orders/<str:order_id>/cancellation/<str:claim_code>/',
         OrderCancellationViewSet.as_view({'put': 'update'})),

    # Order return
    path('api/v1/admin/orders/<str:order_id>/return/', OrderReturnViewSet.as_view({'post': 'create'})),
    path('api/v1/admin/orders/<str:order_id>/return/<str:claim_code>/', OrderReturnViewSet.as_view({'put': 'update'})),

    # Order exchange
    path('api/v1/admin/orders/<str:order_id>/exchange/', OrderExchangeViewSet.as_view({'post': 'create'})),
    path('api/v1/admin/orders/<str:order_id>/exchange/<str:claim_code>/',
         OrderExchangeViewSet.as_view({'put': 'update'})),
    path('api/v1/admin/orders/<str:order_id>/exchangerequests/',
         OrderExchangeRequestViewSet.as_view({'put': 'update'})),

    # Cancellation
    path('api/v1/admin/cancellation/', CancellationViewSet.as_view({'post': 'create', 'put': 'update'})),
    path('api/v1/admin/cancellation/<str:claim_code>/', CancellationViewSet.as_view({'get': 'retrieve'})),

    # Cancellation Request
    path('api/v1/admin/cancellationrequests/', CancellationRequestViewSet.as_view({'post': 'create', 'put': 'update'})),

    # Exchange
    path('api/v1/admin/exchange/', ExchangeViewSet.as_view({'post': 'create', 'put': 'update'})),
    path('api/v1/admin/exchange/<str:claim_code>/', ExchangeViewSet.as_view({'get': 'retrieve'})),

    # Exchange Request
    path('api/v1/admin/exchangerequests/', ExchangeRequestViewSet.as_view({'post': 'create', 'put': 'update'})),

    # Refund
    path('api/v1/admin/refunds/', RefundViewSet.as_view({'get': 'list_refunds'})),
    path('api/v1/admin/refunds/<str:refund_code>/', RefundViewSet.as_view({'get': 'retrieve'})),

    # Return
    path('api/v1/admin/return/', ReturnViewSet.as_view({'post': 'create', 'put': 'update'})),
    path('api/v1/admin/return/<str:claim_code>/', ReturnViewSet.as_view({'get': 'retrieve'})),

    # Return Request
    path('api/v1/admin/returnrequests/', ReturnRequestViewSet.as_view({'post': 'create', 'put': 'update'})),

    # Shipments
    path('api/v1/admin/shipments/', ShipmentsViewSet.as_view({'post': 'create', 'put': 'update'})),

    # Orders shipments
    path('api/v1/admin/orders/<str:order_id>/shipments/', OrderShipmentViewSet.as_view(
        {'get': 'list_order_shipments', 'post': 'create'})),
    path('api/v1/admin/orders/<str:order_id>/shipments/<str:shipping_code>/', OrderShipmentViewSet.as_view(
        {'put': 'update', 'delete': 'destroy'})),

    # # Users
    # path('api/v1/register/', UserViewSet.as_view({'post': 'register'}), name='register'),
    # path('api/v1/update-password/', UserViewSet.as_view({'post': 'update_password'}), name='update_password'),

    # API Schema:
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),

    path(
        "",
        TemplateView.as_view(
            template_name="spectacular/swagger-ui.html",
            extra_context={"schema_url": "schema"},
        ),
        name="swagger-ui",
    ),
    path(
        "redoc/",
        TemplateView.as_view(
            template_name="spectacular/redoc.html", extra_context={"schema_url": "schema"}
        ),
        name="redoc",
    ),
]
