from django.db import models

# Create your models here.



from django.contrib.auth.models import AbstractUser
from django.utils.text import slugify
from django.utils import timezone
from django.core.validators import MinValueValidator
from decimal import Decimal



# =========================================================
# CUSTOM USER
# =========================================================

class CustomUser(AbstractUser):

    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('vendor', 'Vendor'),
        ('customer', 'Customer'),
        ('logistics', 'Logistics'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20, blank=True, null=True)

    address = models.TextField(blank=True, null=True)

    profile_image = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True
    )

    is_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username


# =========================================================
# VENDOR PROFILE
# =========================================================

class VendorProfile(models.Model):

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='vendor_profile'
    )

    business_name = models.CharField(max_length=255)

    cac_number = models.CharField(max_length=100)

    nafdac_number = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    business_address = models.TextField()

    business_logo = models.ImageField(
        upload_to='vendor_logos/',
        blank=True,
        null=True
    )

    is_approved = models.BooleanField(default=False)

    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.0
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.business_name


# =========================================================
# CATEGORY
# =========================================================

class Category(models.Model):

    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)

    image = models.ImageField(
        upload_to='categories/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):

        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# =========================================================
# BRAND
# =========================================================

class Brand(models.Model):

    name = models.CharField(max_length=255)

    logo = models.ImageField(
        upload_to='brands/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name


# =========================================================
# PRODUCT
# =========================================================

class Product(models.Model):

    PRODUCT_TYPES = (
        ('reagent', 'Reagent'),
        ('equipment', 'Equipment'),
        ('pharmaceutical', 'Pharmaceutical'),
        ('consumable', 'Consumable'),
    )

    vendor = models.ForeignKey(
        VendorProfile,
        on_delete=models.CASCADE,
        related_name='products'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True
    )

    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    name = models.CharField(max_length=255)

    slug = models.SlugField(unique=True)

    product_type = models.CharField(
        max_length=30,
        choices=PRODUCT_TYPES
    )

    description = models.TextField()

    specifications = models.TextField(
        blank=True,
        null=True
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    discount_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )

    stock_quantity = models.PositiveIntegerField(default=0)

    sku = models.CharField(
        max_length=100,
        unique=True
    )

    batch_number = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    expiry_date = models.DateField(
        blank=True,
        null=True
    )

    requires_prescription = models.BooleanField(default=False)

    is_available = models.BooleanField(default=True)

    is_featured = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):

        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# =========================================================
# PRODUCT IMAGE
# =========================================================

class ProductImage(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images'
    )

    image = models.ImageField(upload_to='products/')

    def __str__(self):
        return self.product.name


# =========================================================
# CART
# =========================================================

class Cart(models.Model):

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} Cart"


# =========================================================
# CART ITEM
# =========================================================

class CartItem(models.Model):

    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField(default=1)

    added_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_price(self):

        return self.product.price * self.quantity

    def __str__(self):
        return self.product.name


# =========================================================
# ORDER
# =========================================================

class Order(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='orders'
    )

    order_number = models.CharField(
        max_length=100,
        unique=True
    )

    full_name = models.CharField(max_length=255)

    email = models.EmailField()

    phone = models.CharField(max_length=20)

    address = models.TextField()

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    shipping_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    is_paid = models.BooleanField(default=False)

    ordered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.order_number


# =========================================================
# ORDER ITEM
# =========================================================

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    vendor = models.ForeignKey(
        VendorProfile,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField()

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    total = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    def save(self, *args, **kwargs):

        self.total = self.quantity * self.price

        super().save(*args, **kwargs)

    def __str__(self):
        return self.product.name


# =========================================================
# PAYMENT
# =========================================================

class Payment(models.Model):

    PAYMENT_METHODS = (
        ('paystack', 'Paystack'),
        ('flutterwave', 'Flutterwave'),
        ('cash', 'Cash'),
    )

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('successful', 'Successful'),
        ('failed', 'Failed'),
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    payment_method = models.CharField(
        max_length=50,
        choices=PAYMENT_METHODS
    )

    transaction_id = models.CharField(
        max_length=255,
        unique=True
    )

    reference = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    is_successful = models.BooleanField(default=False)

    paid_at = models.DateTimeField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def mark_successful(self):
        self.status = "successful"
        self.is_successful = True
        self.paid_at = timezone.now()
        self.save()

    def mark_failed(self):
        self.status = "failed"
        self.save()

    def __str__(self):
        return f"{self.transaction_id} - {self.status}"


# =========================================================
# SHIPPING ADDRESS
# =========================================================

class ShippingAddress(models.Model):

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    full_name = models.CharField(max_length=255)

    phone = models.CharField(max_length=20)

    address = models.TextField()

    city = models.CharField(max_length=100)

    state = models.CharField(max_length=100)

    country = models.CharField(max_length=100)

    default = models.BooleanField(default=False)

    def __str__(self):
        return self.full_name


# =========================================================
# LOGISTICS
# =========================================================

class Logistics(models.Model):

    DELIVERY_STATUS = (
        ('pending', 'Pending'),
        ('picked_up', 'Picked Up'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
    )

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE
    )

    rider = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    tracking_number = models.CharField(
        max_length=255,
        unique=True
    )

    status = models.CharField(
        max_length=50,
        choices=DELIVERY_STATUS,
        default='pending'
    )

    estimated_delivery_date = models.DateField(
        blank=True,
        null=True
    )

    delivered_at = models.DateTimeField(
        blank=True,
        null=True
    )

    def __str__(self):
        return self.tracking_number


# =========================================================
# REVIEW
# =========================================================

class Review(models.Model):

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    rating = models.PositiveIntegerField()

    comment = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.product.name
    
    @property
    def average_rating(self):
        return self.reviews.aggregate(avg=models.Avg('rating'))['avg'] or 0


# =========================================================
# WISHLIST
# =========================================================

class Wishlist(models.Model):

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


# =========================================================
# CHAT ROOM
# =========================================================

class ChatRoom(models.Model):

    customer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='customer_rooms'
    )

    vendor = models.ForeignKey(
        VendorProfile,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.username} Chat"


# =========================================================
# CHAT MESSAGE
# =========================================================

class ChatMessage(models.Model):

    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.CASCADE,
        related_name='messages'
    )

    sender = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.sender.username


# =========================================================
# NOTIFICATION
# =========================================================

class Notification(models.Model):

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    title = models.CharField(max_length=255)

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# =========================================================
# COUPON
# =========================================================

class Coupon(models.Model):

    code = models.CharField(
        max_length=50,
        unique=True
    )

    discount_percent = models.PositiveIntegerField()

    valid_from = models.DateTimeField()

    valid_to = models.DateTimeField()

    active = models.BooleanField(default=True)

    def __str__(self):
        return self.code


# =========================================================
# ORDER COUPON
# =========================================================

class OrderCoupon(models.Model):

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE
    )

    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.SET_NULL,
        null=True
    )

    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return self.order.order_number


# =========================================================
# AI CHATBOT LOG
# =========================================================

class ChatBotConversation(models.Model):

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    question = models.TextField()

    response = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username