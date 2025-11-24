from django.urls import path
from . import views

urlpatterns = [

    # USER PAGES
    path('', views.product_list_view, name='product_list'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.cart_add_view, name='cart_add'),
    path('cart/remove/<int:item_index>/', views.cart_remove_view, name='cart_remove'),
    path('my-orders/', views.my_orders_view, name='my_orders'),
    path('place-order/', views.place_order_view, name='place_order'),

    # AUTH
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # CUSTOM ADMIN PANEL (RENAMED TO AVOID CONFLICT)
    path('admin-panel/login/', views.admin_login_view, name='admin_login'),
    path('admin-panel/dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # ADMIN PRODUCTS
    path('admin-panel/products/', views.admin_products, name='admin_products'),
    path('admin-panel/products/add/', views.admin_product_add, name='admin_product_add'),
    path('admin-panel/products/edit/<int:product_id>/', views.admin_product_edit, name='admin_product_edit'),
    path('admin-panel/products/delete/<int:product_id>/', views.admin_product_delete, name='admin_product_delete'),

    # ADMIN ORDERS
    path('admin-panel/orders/', views.admin_orders_view, name='admin_orders'),
    path('admin-panel/orders/update/<int:order_id>/', views.admin_update_order_status_view, name='admin_update_order_status'),
]
