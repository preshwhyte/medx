from django.contrib import admin

# Register your models here.

from django.contrib.auth.admin import UserAdmin
from .models import *


# =========================================================
# CUSTOM USER ADMIN
# =========================================================
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Extra Info", {
            "fields": (
                "role",
                "phone",
                "address",
                "profile_image",
                "is_verified",
                "created_at",
            )
        }),
    )

    list_display = ("username", "email", "role", "is_verified", "is_staff")
    list_filter = ("role", "is_verified", "is_staff")


# =========================================================
# VENDOR
# =========================================================
@admin.register(VendorProfile)
class VendorProfileAdmin(admin.ModelAdmin):
    list_display = ("business_name", "user", "is_approved", "rating", "created_at")
    list_filter = ("is_approved",)
    search_fields = ("business_name", "user__username")


# =========================================================
# CATEGORY
# =========================================================
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    prepopulated_fields = {"slug": ("name",)}


# =========================================================
# BRAND
# =========================================================
@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name",)


# =========================================================
# PRODUCT IMAGES INLINE
# =========================================================
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


# =========================================================
# PRODUCT
# =========================================================
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "vendor",
        "category",
        "price",
        "stock_quantity",
        "is_available",
        "is_featured",
    )
    list_filter = ("is_available", "is_featured", "category", "product_type")
    search_fields = ("name", "sku", "vendor__business_name")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductImageInline]


# =========================================================
# CART
# =========================================================
class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at")
    inlines = [CartItemInline]


# =========================================================
# ORDER ITEMS INLINE
# =========================================================
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


# =========================================================
# ORDER
# =========================================================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "user",
        "total_amount",
        "status",
        "is_paid",
        "ordered_at",
    )
    list_filter = ("status", "is_paid")
    search_fields = ("order_number", "user__username")
    inlines = [OrderItemInline]


# =========================================================
# PAYMENT
# =========================================================
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("transaction_id", "order", "amount", "is_successful", "paid_at")
    list_filter = ("is_successful",)


# =========================================================
# SHIPPING ADDRESS
# =========================================================
@admin.register(ShippingAddress)
class ShippingAddressAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "city", "state", "default")


# =========================================================
# LOGISTICS
# =========================================================
@admin.register(Logistics)
class LogisticsAdmin(admin.ModelAdmin):
    list_display = ("tracking_number", "order", "status", "rider")


# =========================================================
# REVIEW
# =========================================================
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "created_at")
    list_filter = ("rating",)


# =========================================================
# WISHLIST
# =========================================================
@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "created_at")


# =========================================================
# CHAT
# =========================================================
@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ("customer", "vendor", "created_at")


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("room", "sender", "is_read", "timestamp")


# =========================================================
# NOTIFICATION
# =========================================================
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'user',
        'is_read',
        'created_at'
    )

    list_filter = (
        'is_read',
        'created_at'
    )

    search_fields = (
        'title',
        'message',
        'user__username'
    )


# =========================================================
# COUPON
# =========================================================
@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_percent", "active", "valid_from", "valid_to")


# =========================================================
# ORDER COUPON
# =========================================================
@admin.register(OrderCoupon)
class OrderCouponAdmin(admin.ModelAdmin):
    list_display = ("order", "coupon", "discount_amount")


# =========================================================
# CHATBOT LOG
# =========================================================
@admin.register(ChatBotConversation)
class ChatBotConversationAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at")