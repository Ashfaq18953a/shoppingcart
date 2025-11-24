from django.urls import path
from . import views

urlpatterns = [
    # ADMIN LOGIN
    path('login/', views.admin_login_view, name='admin_login'),

    # ADMIN DASHBOARD
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # PRODUCT MANAGEMENT
    path('products/', views.admin_products, name='admin_products'),
    path('products/add/', views.admin_product_add, name='admin_product_add'),
    path('products/edit/<int:product_id>/', views.admin_product_edit, name='admin_product_edit'),
    path('products/delete/<int:product_id>/', views.admin_product_delete, name='admin_product_delete'),

    # ORDER MANAGEMENT
    path('orders/', views.admin_orders_view, name='admin_orders'),
    path('orders/update/<int:order_id>/', views.admin_update_order_status_view, name='admin_update_order_status'),
]
