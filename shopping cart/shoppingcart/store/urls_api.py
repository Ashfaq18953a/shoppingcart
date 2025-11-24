from django.urls import path
from . import views

urlpatterns = [
    path('register', views.api_register, name='api_register'),
    path('login', views.api_login, name='api_login'),
    path('products', views.api_products, name='api_products'),
    path('cart', views.api_cart_add, name='api_cart_add'),
    path('cart/<int:item_index>', views.api_cart_remove, name='api_cart_remove'),
    path('orders', views.api_orders_place, name='api_orders_place'),
    path('admin/orders', views.api_admin_orders, name='api_admin_orders'),
    path('admin/orders/<int:order_id>', views.api_admin_update_order, name='api_admin_update_order'),
]
