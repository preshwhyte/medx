from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),

        # AUTH
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # PROFILE
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.update_profile_view, name='edit_profile'),

    # VENDOR
    path('vendor/create/', views.create_vendor_profile, name='create_vendor_profile'),
   

    # PRODUCTS
path('products/', views.product_list, name='product_list'),

path(
    'product/<slug:slug>/',
    views.product_detail,
    name='product_detail'
),

# VENDOR PRODUCTS
path(
    'vendor/products/',
    views.vendor_products,
    name='vendor_products'
),

path(
    'vendor/add-product/',
    views.add_product,
    name='add_product'
),

path(
    'vendor/edit-product/<slug:slug>/',
    views.edit_product,
    name='edit_product'
),

path(
    'vendor/delete-product/<slug:slug>/',
    views.delete_product,
    name='delete_product'
),
# CATEGORY
path('categories/', views.category_list, name='category_list'),
path('categories/add/', views.add_category, name='add_category'),
path('categories/edit/<int:id>/', views.edit_category, name='edit_category'),
path('categories/delete/<int:id>/', views.delete_category, name='delete_category'),

path(
    'category/<slug:slug>/',
    views.category_products,
    name='category_products'
),

# BRAND
path('brands/', views.brand_list, name='brand_list'),
path('brands/add/', views.add_brand, name='add_brand'),
path('brands/edit/<int:id>/', views.edit_brand, name='edit_brand'),
path('brands/delete/<int:id>/', views.delete_brand, name='delete_brand'),



    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/<str:action>/', views.update_cart_item, name='update_cart_item'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),

    path('checkout/', views.checkout, name='checkout'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),

    path('address/add/', views.add_address, name='add_address'),



    
path(
    'payment/initialize/<str:order_number>/',
    views.initialize_payment,
    name='initialize_payment'
),

path(
    'payment/verify/<str:order_number>/',
    views.verify_payment,
    name='verify_payment'
),

path(
    'checkout/paystack/webhook/',
    views.paystack_webhook,
    name='paystack_webhook'
),

path("order-success/<int:order_id>/", views.order_success, name="order_success"),

path("orders/", views.order_list, name="order_list"),



path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

path("admin_users/users/", views.admin_users, name="admin_users"),

path("admin_users/vendors/", views.admin_vendors, name="admin_vendors"),

path("admin_users/products/", views.admin_products, name="admin_products"),

path("admin_users/orders/", views.admin_orders, name="admin_orders"),
path(
    "admin_users/orders/<int:order_id>/mark-paid/",
    views.mark_order_paid,
    name="mark_order_paid"
),



path("vendor/dashboard/", views.vendor_dashboard, name="vendor_dashboard"),

path(
    "vendor/products/",
    views.vendor_products,
    name="vendor_products"
),

path(
    'vendor/orders/',
    views.vendor_orders,
    name='vendor_orders'
),

path(
    "vendor/earnings/",
    views.vendor_earnings,
    name="vendor_earnings"
),


path(
        'dashboard/',
        views.logistics_dashboard,
        name='logistics_dashboard'
    ),

    path(
        'deliveries/',
        views.delivery_list,
        name='delivery_list'
    ),

    path(
        'delivery/<str:tracking_number>/',
        views.delivery_detail,
        name='delivery_detail'
    ),

    path(
        'delivery/<str:tracking_number>/assign-rider/',
        views.assign_rider,
        name='assign_rider'
    ),

    path(
        'delivery/<str:tracking_number>/update-status/',
        views.update_delivery_status,
        name='update_delivery_status'
    ),

    path("admin_u/users/", views.manage_users, name="manage_users"),
    path("admin_u/users/<int:user_id>/update-role/", views.update_user_role, name="update_user_role"),
    path("admin_u/users/<int:user_id>/toggle-status/", views.toggle_user_status, name="toggle_user_status"),

path("cart/", views.cart_view, name="cart_view"),
path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
path("cart/remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
path("cart/update/<int:item_id>/", views.update_cart, name="update_cart"),

path('product/<int:product_id>/review/', views.add_review, name='add_review'),

path('admin_u/payments/', views.payment_list, name='payment_list'),


 path(
        'notifications/',
        views.notification_list,
        name='notifications'
    ),

    path(
        'notifications/read/<int:pk>/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),

    path(
        'notifications/read-all/',
        views.mark_all_notifications_read,
        name='mark_all_notifications_read'
    ),





    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='auth/password_reset.html'
        ),
        name='password_reset'
    ),

    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='auth/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='auth/password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),

    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='auth/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),
]





