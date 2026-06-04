from datetime import timedelta
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .forms import BrandForm, CategoryForm, CustomUserCreationForm, CustomUserUpdateForm, ProductForm, ReviewForm, VendorProfileForm
from .models import Cart, CartItem, CustomUser, Order, OrderItem, ProductImage, ShippingAddress, VendorProfile
from decimal import Decimal
from django.db.models import Q, Sum, Count
import random
import requests
import uuid
from uuid import uuid4
from django.db import transaction
# Create your views here.

from .models import Product, Category, Brand


def home(request):
    # Featured products (homepage highlight)
    featured_products = Product.objects.filter(
        is_featured=True,
        is_available=True
    )[:8]

    # Latest products
    latest_products = Product.objects.filter(
        is_available=True
    ).order_by('-created_at')[:12]

    # Categories
    categories = Category.objects.all()[:10]

    # Brands
    brands = Brand.objects.all()[:8]

    context = {
        'featured_products': featured_products,
        'latest_products': latest_products,
        'categories': categories,
        'brands': brands,
    }

    return render(request, 'core/home.html', context)



def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)

        if form.is_valid():
            user = form.save(commit=False)

            # 🚨 FORCE ROLE = CUSTOMER (IGNORE FORM INPUT)
            user.role = 'customer'

            user.save()

            login(request, user)
            messages.success(request, "Account created successfully!")

            return redirect('home')

    else:
        form = CustomUserCreationForm()

    return render(request, 'auth/register.html', {'form': form})


@staff_member_required
def manage_users(request):
    users = CustomUser.objects.all().order_by('-id')

    return render(request, "admin/manage_users.html", {
        "users": users
    })


@staff_member_required
def update_user_role(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)

    if request.method == "POST":
        role = request.POST.get("role")

        if role in ["customer", "vendor", "logistics", "admin"]:
            user.role = role
            user.save()
            messages.success(request, "User role updated successfully")
        else:
            messages.error(request, "Invalid role selected")

    return redirect("manage_users")


@staff_member_required
def toggle_user_status(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)

    # prevent admin from deactivating themselves accidentally
    if user == request.user:
        messages.error(request, "You cannot deactivate yourself")
        return redirect("manage_users")

    user.is_active = not user.is_active
    user.save()

    status = "activated" if user.is_active else "deactivated"
    messages.success(request, f"User has been {status}")

    return redirect("manage_users")

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Login successful!")

            # Role-based redirect
            if user.role == 'admin':
                return redirect('admin_dashboard')
            elif user.role == 'vendor':
                return redirect('vendor_dashboard')
            elif user.role == 'logistics':
                return redirect('logistics_dashboard')
            else:
                return redirect('home')

        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'auth/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully")
    return redirect('login')

def profile_view(request):
    if not request.user.is_authenticated:
        return redirect('login')

    return render(request, 'auth/profile.html', {
        'user': request.user
    })

def update_profile_view(request):
    if not request.user.is_authenticated:
        return redirect('login')

    user = request.user

    if request.method == 'POST':
        form = CustomUserUpdateForm(
            request.POST,
            request.FILES,
            instance=user
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully")
            return redirect('profile')

    else:
        form = CustomUserUpdateForm(instance=user)

    return render(request, 'auth/edit_profile.html', {
        'form': form
    })

def create_vendor_profile(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'vendor':
        return redirect('home')

    try:
        existing = VendorProfile.objects.get(user=request.user)
        return redirect('vendor_dashboard')
    except VendorProfile.DoesNotExist:
        pass

    if request.method == 'POST':
        form = VendorProfileForm(request.POST, request.FILES)

        if form.is_valid():
            vendor = form.save(commit=False)
            vendor.user = request.user
            vendor.save()

            messages.success(request, "Vendor profile created successfully")
            return redirect('vendor_dashboard')

    else:
        form = VendorProfileForm()

    return render(request, 'auth/vendor_profile.html', {
        'form': form
    })

def vendor_dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'vendor':
        return redirect('home')

    try:
        vendor = request.user.vendor_profile
    except:
        return redirect('create_vendor_profile')

    products = vendor.products.all()

    return render(request, 'vendor/dashboard.html', {
        'vendor': vendor,
        'products': products
    })




@login_required
def add_category(request):

    if request.user.role != 'admin':
        return redirect('home')

    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('category_list')

    else:
        form = CategoryForm()

    return render(request, 'category/add_category.html', {
        'form': form
    })

@login_required
def category_list(request):

    categories = Category.objects.all()

    return render(request, 'category/category_list.html', {
        'categories': categories
    })

@login_required
def edit_category(request, id):

    category = get_object_or_404(Category, id=id)

    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)

        if form.is_valid():
            form.save()
            return redirect('category_list')

    else:
        form = CategoryForm(instance=category)

    return render(request, 'category/edit_category.html', {
        'form': form
    })

@login_required
def delete_category(request, id):

    category = get_object_or_404(Category, id=id)
    category.delete()

    return redirect('category_list')




@login_required
def add_brand(request):

    if request.user.role != 'admin':
        return redirect('home')

    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('brand_list')

    else:
        form = BrandForm()

    return render(request, 'brand/add_brand.html', {
        'form': form
    })

@login_required
def brand_list(request):

    brands = Brand.objects.all()

    return render(request, 'brand/brand_list.html', {
        'brands': brands
    })

@login_required
def edit_brand(request, id):

    brand = get_object_or_404(Brand, id=id)

    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES, instance=brand)

        if form.is_valid():
            form.save()
            return redirect('brand_list')

    else:
        form = BrandForm(instance=brand)

    return render(request, 'brand/edit_brand.html', {
        'form': form
    })

@login_required
def delete_brand(request, id):

    brand = get_object_or_404(Brand, id=id)
    brand.delete()

    return redirect('brand_list')
# =========================
# PRODUCT
# =========================
@login_required
def add_product(request):

    if request.user.role != 'vendor':
        messages.error(request, "Access denied")
        return redirect('home')

    if not hasattr(request.user, 'vendor_profile'):
        messages.error(request, "Vendor profile not found")
        return redirect('home')

    vendor = request.user.vendor_profile

    if request.method == 'POST':

        form = ProductForm(request.POST, request.FILES)

        print("POST DATA:", request.POST)
        print("FILES:", request.FILES)
        print("FORM VALID:", form.is_valid())

        if form.is_valid():

            product = form.save(commit=False)
            product.vendor = vendor
            product.is_available = True
            product.save()

            images = request.FILES.getlist('images')

            for img in images:
                ProductImage.objects.create(
                    product=product,
                    image=img
                )

            messages.success(request, "Product added successfully")
            return redirect('vendor_products')

        else:
            print("FORM ERRORS:", form.errors)
            messages.error(request, "Please correct the errors below")

    else:
        form = ProductForm()

    return render(request, 'vendor/add_product.html', {'form': form})


@login_required
def vendor_products(request):

    # 1. Role check
    if request.user.role != 'vendor':
        messages.error(request, "Access denied")
        return redirect('home')

    # 2. Vendor safety check
    try:
        vendor = request.user.vendor_profile
    except VendorProfile.DoesNotExist:
        messages.error(request, "Vendor profile not found")
        return redirect('home')

    # 3. Optimized query (important for scaling)
    products = Product.objects.filter(
        vendor=vendor
    ).select_related('category', 'brand').order_by('-created_at')

    # 4. Optional stats (useful for dashboard)
    total_products = products.count()
    active_products = products.filter(is_available=True).count()
    featured_products = products.filter(is_featured=True).count()

    context = {
        'products': products,
        'total_products': total_products,
        'active_products': active_products,
        'featured_products': featured_products,
    }

    return render(
        request,
        'vendor/vendor_products.html',
        context
    )

@login_required
def edit_product(request, slug):

    product = get_object_or_404(Product, slug=slug)

    # 1. Ownership check
    if request.user != product.vendor.user:
        messages.error(request, "Unauthorized access")
        return redirect('home')

    if request.method == 'POST':

        # 2. FIX: include FILES
        form = ProductForm(request.POST, request.FILES, instance=product)

        if form.is_valid():

            product = form.save()

            # 3. OPTIONAL: handle new images upload
            images = request.FILES.getlist('images')

            for img in images:
                ProductImage.objects.create(
                    product=product,
                    image=img
                )

            messages.success(request, "Product updated successfully")

            return redirect('vendor_products')

        else:
            messages.error(request, "Please correct the errors below")

    else:
        form = ProductForm(instance=product)

    return render(
        request,
        'vendor/edit_product.html',
        {
            'form': form,
            'product': product
        }
    )

@login_required
def delete_product(request, slug):

    product = get_object_or_404(Product, slug=slug)

    # Ownership check
    if request.user != product.vendor.user:
        messages.error(request, "Unauthorized")
        return redirect('home')

    if request.method == "POST":

        product.delete()

        messages.success(request, "Product deleted successfully")

        return redirect('vendor_products')

    return render(
        request,
        'vendor/confirm_delete.html',
        {'product': product}
    )


def product_list(request):

    # =========================
    # BASE QUERYSET
    # =========================
    products = Product.objects.filter(
        is_available=True
    ).select_related(
        'category',
        'brand',
        'vendor'
    ).prefetch_related(
        'images'
    )

    # =========================
    # SEARCH FUNCTIONALITY
    # =========================
    query = request.GET.get("q", "")

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(specifications__icontains=query) |
            Q(sku__icontains=query) |
            Q(product_type__icontains=query) |
            Q(category__name__icontains=query) |
            Q(brand__name__icontains=query)
        ).distinct()

    # =========================
    # OPTIONAL FILTERS (EXTENSIBLE)
    # =========================

    category = request.GET.get("category")
    brand = request.GET.get("brand")

    if category:
        products = products.filter(category__slug=category)

    if brand:
        products = products.filter(brand__id=brand)

    # =========================
    # SORTING (OPTIONAL)
    # =========================

    sort = request.GET.get("sort")

    if sort == "price_low":
        products = products.order_by("price")

    elif sort == "price_high":
        products = products.order_by("-price")

    elif sort == "latest":
        products = products.order_by("-created_at")

    elif sort == "featured":
        products = products.order_by("-is_featured", "-created_at")

    else:
        products = products.order_by("-created_at")

    # =========================
    # PAGINATION
    # =========================
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # =========================
    # CONTEXT
    # =========================
    context = {
        'products': page_obj,
        'query': query,
    }

    return render(
        request,
        'products/product_list.html',
        context
    )

def product_detail(request, slug):

    product = get_object_or_404(
        Product.objects.select_related(
            'category',
            'brand',
            'vendor'
        ).prefetch_related(
            'images',
            'reviews'
        ),
        slug=slug,
        is_available=True
    )

    # Safe related products (avoid None category crash)
    related_products = Product.objects.filter(
        category=product.category
    ).filter(
        is_available=True
    ).exclude(
        id=product.id
    ).select_related(
        'category',
        'brand'
    ).prefetch_related(
        'images'
    )[:4]

    # Ordered reviews (newest first)
    reviews = product.reviews.select_related(
        'user'
    ).order_by('-created_at')

    context = {
        'product': product,
        'related_products': related_products,
        'reviews': reviews,
    }

    return render(
        request,
        'products/product_detail.html',
        context
    )


@login_required
def add_to_cart(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    # get or create cart
    cart, created = Cart.objects.get_or_create(user=request.user)

    # check if item exists
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()
    else:
        cart_item.quantity = 1
        cart_item.save()

    messages.success(request, "Item added to cart")
    return redirect('cart_detail')

@login_required
def cart_detail(request):

    if not request.user.is_authenticated:
        messages.warning(request, "You must be logged in to access your cart.")
        return redirect('login')

    cart, created = Cart.objects.get_or_create(user=request.user)

    items = cart.items.select_related('product')

    total = sum(item.total_price for item in items)

    return render(request, 'cart/cart_detail.html', {
        'cart': cart,
        'items': items,
        'total': total
    })


@login_required
def update_cart_item(request, item_id, action):

    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    if action == "increase":
        item.quantity += 1

    elif action == "decrease":
        item.quantity -= 1
        if item.quantity <= 0:
            item.delete()
            return redirect('cart_detail')

    item.save()

    return redirect('cart_detail')

@login_required
def remove_from_cart(request, item_id):

    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    item.delete()

    messages.success(request, "Item removed from cart")

    return redirect('cart_detail')




@login_required
def checkout(request):

    # =========================
    # SAFE CART FETCH
    # =========================
    cart, created = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('product')

    if not items.exists():
        messages.error(request, "Your cart is empty")
        return redirect('product_list')

    addresses = ShippingAddress.objects.filter(user=request.user)

    # =========================
    # TOTAL CALCULATION
    # =========================
    subtotal = sum(item.total_price for item in items)
    shipping_fee = Decimal("0.00")
    grand_total = subtotal + shipping_fee

    # =========================
    # HANDLE POST
    # =========================
    if request.method == "POST":

        address_id = request.POST.get("address")
        payment_method = request.POST.get("payment_method")

        # -------------------------
        # VALIDATION
        # -------------------------
        if not address_id:
            messages.error(request, "Please select a shipping address")
            return redirect("checkout")

        # FIXED: use paystack instead of "online"
        if payment_method not in ["cash", "paystack"]:
            messages.error(request, "Invalid payment method")
            return redirect("checkout")

        address = get_object_or_404(
            ShippingAddress,
            id=address_id,
            user=request.user
        )

        order_number = f"MB-{random.randint(100000, 999999)}"

        # =========================
        # CREATE ORDER (ATOMIC)
        # =========================
        with transaction.atomic():

            order = Order.objects.create(
                user=request.user,
                order_number=order_number,
                full_name=address.full_name,
                email=request.user.email,
                phone=address.phone,
                address=f"{address.address}, {address.city}, {address.state}",
                total_amount=grand_total,
                shipping_fee=shipping_fee,
                status="pending",
                is_paid=False
            )

            # PUT IT HERE
            tracking_number = f"TRK-{uuid4().hex[:10].upper()}"

            Logistics.objects.create(
                order=order,
                tracking_number=tracking_number,
            )

            # CREATE ORDER ITEMS
            # CREATE ORDER ITEMS
            # CREATE ORDER ITEMS
            for item in items:

                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    vendor=item.product.vendor,
                    quantity=item.quantity,
                    price=item.product.price,
                    total=item.total_price
                )

                # =========================
                # REDUCE PRODUCT STOCK
                # =========================
                product = item.product

                if product.stock_quantity >= item.quantity:

                    product.stock_quantity -= item.quantity
                    product.save()

                else:

                    messages.error(
                        request,
                        f"{product.name} does not have enough stock."
                    )

                    return redirect("cart")

        # =========================
        # CASH ON DELIVERY FLOW
        # =========================
        if payment_method == "cash":

            Payment.objects.create(
                order=order,
                payment_method="cash",
                transaction_id=f"COD-{order.order_number}",
                amount=grand_total,
                is_successful=True
            )

            order.status = "processing"
            order.is_paid = False
            order.save()

            cart.items.all().delete()

            messages.success(
                request,
                "Order placed successfully (Cash on Delivery)"
            )

            return redirect("order_success", order.id)

        # =========================
        # ONLINE PAYMENT FLOW (PAYSTACK)
        # =========================
        else:

            messages.info(
                request,
                "Redirecting to secure payment gateway..."
            )

            return redirect(
                "initialize_payment",
                order_number=order.order_number
            )

    # =========================
    # GET REQUEST
    # =========================
    return render(request, "checkout/checkout.html", {
        "cart": cart,
        "items": items,
        "addresses": addresses,
        "subtotal": subtotal,
        "shipping_fee": shipping_fee,
        "total_price": grand_total
    })

@login_required
def order_list(request):

    orders = Order.objects.filter(user=request.user).order_by("-ordered_at")

    return render(request, "orders/order_list.html", {
        "orders": orders
    })


@login_required
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    # MESSAGE LOGIC
    if order.is_paid:

        status_message = "Payment successful! Your order has been confirmed."

        Notification.objects.create(
            user=request.user,
            title='Payment Successful',
            message=f'Your payment for order #{order.order_number} was successful.'
        )

    else:

        status_message = "Your order has been placed successfully. Payment pending."

        Notification.objects.create(
            user=request.user,
            title='Order Placed',
            message=f'Your order #{order.order_number} has been placed successfully and is pending payment.'
        )

    return render(
        request,
        "checkout/order_success.html",
        {
            "order": order,
            "status_message": status_message
        }
    )


@login_required
def add_address(request):

    if request.method == "POST":

        ShippingAddress.objects.create(
            user=request.user,
            full_name=request.POST.get("full_name"),
            phone=request.POST.get("phone"),
            address=request.POST.get("address"),
            city=request.POST.get("city"),
            state=request.POST.get("state"),
            country=request.POST.get("country"),
            default=True
        )

        messages.success(request, "Address added successfully")
        return redirect("checkout")

    return render(request, "checkout/add_address.html")



import requests
import uuid

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .models import *


# ======================================================
# INITIALIZE PAYMENT
# ======================================================
@login_required
def initialize_payment(request, order_number):

    order = get_object_or_404(
        Order,
        order_number=order_number,
        user=request.user
    )

    # =====================================
    # PREVENT DOUBLE PAYMENT
    # =====================================
    if order.is_paid:
        messages.info(request, "Order already paid")
        return redirect('order_success', order.id)

    # =====================================
    # VALIDATE ORDER AMOUNT
    # =====================================
    if not order.total_amount or order.total_amount <= 0:
        messages.error(request, "Invalid order amount")
        return redirect('checkout')

    amount = int(order.total_amount * 100)  # convert to kobo

    # =====================================
    # PAYSTACK SETUP
    # =====================================
    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }

    # IMPORTANT: this is NOT webhook, this is redirect after payment page
    callback_url = request.build_absolute_uri(
        reverse('verify_payment', args=[order.order_number])
    )

    # =====================================
    # PAYLOAD
    # =====================================
    payload = {
        "email": order.email,
        "amount": amount,
        "callback_url": callback_url,
        "reference": str(uuid.uuid4()),
    }

    # =====================================
    # CALL PAYSTACK API
    # =====================================
    try:
        response = requests.post(
            "https://api.paystack.co/transaction/initialize",
            json=payload,
            headers=headers,
            timeout=15
        )
        response_data = response.json()

    except requests.exceptions.RequestException:
        messages.error(request, "Network error. Please try again.")
        return redirect('checkout')

    # =====================================
    # SUCCESS
    # =====================================
    if response_data.get("status") and response_data.get("data"):

        data = response_data["data"]
        auth_url = data.get("authorization_url")
        reference = data.get("reference")

        if not auth_url or not reference:
            messages.error(request, "Payment gateway error. Try again.")
            return redirect('checkout')

        # =====================================
        # CREATE / UPDATE PAYMENT RECORD
        # =====================================
        Payment.objects.update_or_create(
            order=order,
            defaults={
                "payment_method": "paystack",
                "transaction_id": reference,
                "amount": order.total_amount,
                "is_successful": False
            }
        )

        # Optional: store reference in session (not required if DB used)
        request.session['payment_reference'] = reference

        # =====================================
        # REDIRECT TO PAYSTACK
        # =====================================
        return redirect(auth_url)

    # =====================================
    # FAILURE
    # =====================================
    message = response_data.get("message", "Unable to initialize payment")
    messages.error(request, message)

    return redirect('checkout')
# ======================================================
# VERIFY PAYMENT
# ======================================================
@login_required
def verify_payment(request, order_number):

    order = get_object_or_404(
        Order,
        order_number=order_number,
        user=request.user
    )

    reference = request.GET.get('reference')

    if not reference:
        messages.error(request, "Payment reference missing")
        return redirect('checkout')

    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
    }

    try:
        response = requests.get(
            f"https://api.paystack.co/transaction/verify/{reference}",
            headers=headers,
            timeout=10
        )
        response_data = response.json()

    except requests.exceptions.RequestException:
        messages.error(request, "Network error. Please try again.")
        return redirect('checkout')

    # ======================================
    # SUCCESS CHECK
    # ======================================
    if (
        response_data.get('status') is True and
        response_data.get('data', {}).get('status') == 'success'
    ):

        if not order.is_paid:

            order.is_paid = True
            order.status = 'processing'
            order.save()

            # CREATE / UPDATE PAYMENT RECORD
            Payment.objects.update_or_create(
                order=order,
                defaults={
                    "payment_method": "paystack",
                    "transaction_id": reference,
                    "amount": order.total_amount,
                    "is_successful": True,
                }
            )

            # REDUCE STOCK
            for item in order.items.select_related('product'):

                product = item.product
                product.stock_quantity -= item.quantity

                if product.stock_quantity <= 0:
                    product.stock_quantity = 0
                    product.is_available = False

                product.save()

            # CLEAR CART
            Cart.objects.filter(user=request.user).delete()

        messages.success(request, "Payment successful")

        return redirect('order_success', order.id)

    # ======================================
    # FAILED PAYMENT
    # ======================================
    messages.error(request, "Payment verification failed")
    return redirect('checkout')


# ======================================================
# ORDER SUCCESS
# ======================================================
import json
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse, HttpResponseForbidden
from django.utils import timezone


@csrf_exempt
def paystack_webhook(request):

    if request.method != "POST":
        return HttpResponse(status=405)

    payload = json.loads(request.body)

    event = payload.get("event")
    data = payload.get("data", {})

    # We only care about successful payments
    if event == "charge.success":

        reference = data.get("reference")
        amount = data.get("amount") / 100  # convert kobo to naira
        status = data.get("status")

        try:
            payment = Payment.objects.get(transaction_id=reference)

            if status == "success" and not payment.is_successful:

                payment.is_successful = True
                payment.paid_at = timezone.now()
                payment.save()

                order = payment.order
                order.is_paid = True
                order.status = "processing"
                order.save()

                # reduce stock
                for item in order.items.all():
                    product = item.product
                    product.stock_quantity -= item.quantity

                    if product.stock_quantity <= 0:
                        product.is_available = False

                    product.save()

        except Payment.DoesNotExist:
            pass

    return HttpResponse(status=200)


@login_required
def admin_dashboard(request):
    if request.user.role != "admin":
        return HttpResponseForbidden("Access Denied")

    # =========================
    # BASIC COUNTS
    # =========================
    total_users = CustomUser.objects.count()
    total_vendors = VendorProfile.objects.count()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()

    # =========================
    # ORDER STATUS BREAKDOWN
    # =========================
    pending_orders = Order.objects.filter(status='pending').count()
    processing_orders = Order.objects.filter(status='processing').count()
    delivered_orders = Order.objects.filter(status='delivered').count()

    # =========================
    # REVENUE (PAID ORDERS ONLY)
    # =========================
    total_revenue = Payment.objects.filter(
        is_successful=True
    ).aggregate(total=Sum('amount'))['total'] or 0

    # =========================
    # RECENT DATA
    # =========================
    recent_orders = Order.objects.select_related('user').order_by('-ordered_at')[:5]
    recent_products = Product.objects.select_related('vendor').order_by('-created_at')[:5]
    recent_users = CustomUser.objects.order_by('-date_joined')[:5]

    # =========================
    # LOW STOCK PRODUCTS
    # =========================
    low_stock_products = Product.objects.filter(stock_quantity__lte=5)[:10]

    # =========================
    # MONTHLY REVENUE (LAST 6 MONTHS)
    # =========================
    today = timezone.now()
    last_6_months = today - timedelta(days=180)

    monthly_payments = Payment.objects.filter(
        is_successful=True,
        created_at__gte=last_6_months
    )

    context = {
        "total_users": total_users,
        "total_vendors": total_vendors,
        "total_products": total_products,
        "total_orders": total_orders,

        "pending_orders": pending_orders,
        "processing_orders": processing_orders,
        "delivered_orders": delivered_orders,

        "total_revenue": total_revenue,

        "recent_orders": recent_orders,
        "recent_products": recent_products,
        "recent_users": recent_users,

        "low_stock_products": low_stock_products,
    }

    return render(request, "admin/dashboard.html", context)

@login_required
def admin_users(request):

    if request.user.role != "admin":
        return HttpResponseForbidden("Access Denied")

    query = request.GET.get("q")
    role_filter = request.GET.get("role")

    users = CustomUser.objects.all().order_by("-created_at")

    # SEARCH
    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query)
        )

    # FILTER BY ROLE
    if role_filter:
        users = users.filter(role=role_filter)

    # COUNTS
    total_users = CustomUser.objects.count()
    admins = CustomUser.objects.filter(role="admin").count()
    vendors = CustomUser.objects.filter(role="vendor").count()
    customers = CustomUser.objects.filter(role="customer").count()
    logistics = CustomUser.objects.filter(role="logistics").count()

    return render(request, "admin/users.html", {
        "users": users,
        "total_users": total_users,
        "admins": admins,
        "vendors": vendors,
        "customers": customers,
        "logistics": logistics,
    })

@login_required
def admin_vendors(request):
    if request.user.role != "admin":
        return HttpResponseForbidden("Access Denied")

    # =========================
    # SEARCH
    # =========================
    query = request.GET.get("q", "")

    vendors = VendorProfile.objects.select_related("user").annotate(
        product_count=Count("products")
    )

    if query:
        vendors = vendors.filter(
            business_name__icontains=query
        ) | vendors.filter(
            user__username__icontains=query
        )

    vendors = vendors.order_by("-id")

    # =========================
    # STATS
    # =========================
    total_vendors = VendorProfile.objects.count()
    active_vendors = VendorProfile.objects.filter(user__is_active=True).count()
    total_products = Product.objects.count()

    context = {
        "vendors": vendors,
        "query": query,
        "total_vendors": total_vendors,
        "active_vendors": active_vendors,
        "total_products": total_products,
    }

    return render(request, "admin/vendors.html", context)


@login_required
def admin_products(request):
    if request.user.role != "admin":
        return HttpResponseForbidden("Access Denied")

    # =========================
    # SEARCH + FILTER
    # =========================
    query = request.GET.get("q", "")
    status = request.GET.get("status", "")
    vendor_id = request.GET.get("vendor", "")

    products = Product.objects.select_related("vendor", "vendor__user")

    if query:
        products = products.filter(name__icontains=query)

    if status == "low_stock":
        products = products.filter(stock_quantity__lte=5)

    if status == "out_of_stock":
        products = products.filter(stock_quantity=0)

    if vendor_id:
        products = products.filter(vendor_id=vendor_id)

    products = products.order_by("-created_at")

    # =========================
    # STATS
    # =========================
    total_products = Product.objects.count()
    low_stock = Product.objects.filter(stock_quantity__lte=5).count()
    out_of_stock = Product.objects.filter(stock_quantity=0).count()
    active_products = Product.objects.filter(is_available=True).count()

    vendors = VendorProfile.objects.all()

    context = {
        "products": products,
        "vendors": vendors,
        "query": query,
        "status": status,
        "vendor_id": vendor_id,

        "total_products": total_products,
        "low_stock": low_stock,
        "out_of_stock": out_of_stock,
        "active_products": active_products,
    }

    return render(request, "admin/products.html", context)

@login_required
def admin_orders(request):
    if request.user.role != "admin":
        return HttpResponseForbidden("Access Denied")

    # =========================
    # FILTERS
    # =========================
    query = request.GET.get("q", "")
    status = request.GET.get("status", "")
    payment = request.GET.get("payment", "")

    orders = Order.objects.select_related("user").prefetch_related("items", "payments")

    if query:
        orders = orders.filter(
            Q(order_number__icontains=query) |
            Q(user__username__icontains=query) |
            Q(user__email__icontains=query)
        )

    if status:
        orders = orders.filter(status=status)

    if payment == "paid":
        orders = orders.filter(is_paid=True)

    elif payment == "pending":
        orders = orders.filter(is_paid=False)

    orders = orders.order_by("-ordered_at")

    # =========================
    # STATS
    # =========================
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status="pending").count()
    processing_orders = Order.objects.filter(status="processing").count()
    delivered_orders = Order.objects.filter(status="delivered").count()
    cancelled_orders = Order.objects.filter(status="cancelled").count()

    paid_orders = Order.objects.filter(is_paid=True).count()
    unpaid_orders = Order.objects.filter(is_paid=False).count()

    context = {
        "orders": orders,
        "query": query,
        "status": status,
        "payment": payment,

        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "processing_orders": processing_orders,
        "delivered_orders": delivered_orders,
        "cancelled_orders": cancelled_orders,

        "paid_orders": paid_orders,
        "unpaid_orders": unpaid_orders,
    }

    return render(request, "admin/orders.html", context)


@login_required
def mark_order_paid(request, order_id):

    if request.user.role != "admin":
        return HttpResponseForbidden("Access Denied")

    order = get_object_or_404(Order, id=order_id)

    order.is_paid = True
    order.save()

    messages.success(request, f"Order {order.order_number} marked as PAID")

    return redirect("admin_orders")


from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render
from django.db.models import Sum, Count

from .models import VendorProfile, Product, OrderItem


@login_required
def vendor_dashboard(request):

    if request.user.role != "vendor":
        return HttpResponseForbidden("Access Denied")

    # =========================
    # GET VENDOR PROFILE
    # =========================
    try:
        vendor = request.user.vendor_profile
    except VendorProfile.DoesNotExist:
        return HttpResponseForbidden("Vendor profile not found")

    # =========================
    # PRODUCTS
    # =========================
    products = Product.objects.filter(vendor=vendor)

    total_products = products.count()
    low_stock = products.filter(stock_quantity__lte=5).count()
    out_of_stock = products.filter(stock_quantity=0).count()

    # =========================
    # ORDERS (via OrderItems)
    # =========================
    order_items = OrderItem.objects.filter(product__vendor=vendor)

    total_sales_items = order_items.count()
    total_revenue = order_items.aggregate(
        total=Sum("price")
    )["total"] or 0

    # unique orders
    total_orders = order_items.values("order").distinct().count()

    # =========================
    # RECENT DATA
    # =========================
    recent_products = products.order_by("-created_at")[:5]
    recent_sales = order_items.select_related("order", "product").order_by("-id")[:5]

    context = {
        "vendor": vendor,

        "total_products": total_products,
        "low_stock": low_stock,
        "out_of_stock": out_of_stock,

        "total_sales_items": total_sales_items,
        "total_revenue": total_revenue,
        "total_orders": total_orders,

        "recent_products": recent_products,
        "recent_sales": recent_sales,
    }

    return render(request, "vendor/dashboard.html", context)


@login_required
def vendor_products(request):

    # =========================
    # ACCESS CONTROL
    # =========================
    if request.user.role != "vendor":
        return HttpResponseForbidden("Access Denied")

    vendor = request.user.vendor_profile

    # =========================
    # FILTERS
    # =========================
    query = request.GET.get("q", "")
    stock = request.GET.get("stock", "")

    products = Product.objects.filter(vendor=vendor)

    # SEARCH
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

    # STOCK FILTER
    if stock == "low":
        products = products.filter(stock_quantity__lte=5)

    elif stock == "out":
        products = products.filter(stock_quantity=0)

    products = products.order_by("-created_at")

    # =========================
    # STATS
    # =========================
    total_products = products.count()
    low_stock = products.filter(stock_quantity__lte=5).count()
    out_of_stock = products.filter(stock_quantity=0).count()

    context = {
        "products": products,
        "query": query,
        "stock": stock,

        "total_products": total_products,
        "low_stock": low_stock,
        "out_of_stock": out_of_stock,
    }

    return render(request, "vendor/products.html", context)


@login_required
def vendor_orders(request):

    # =========================
    # ONLY VENDORS
    # =========================
    if request.user.role != "vendor":
        return redirect("home")

    # =========================
    # GET VENDOR PROFILE
    # =========================
    try:
        vendor = request.user.vendor_profile
    except:
        messages.error(request, "Vendor profile not found")
        return redirect("home")

    # =========================
    # GET ORDERS FOR VENDOR PRODUCTS
    # =========================
    order_items = OrderItem.objects.filter(
        product__vendor=vendor
    ).select_related(
        'order',
        'product',
        'order__user'
    ).order_by('-order__ordered_at')
    # =========================
    # FILTER BY STATUS
    # =========================
    status = request.GET.get("status")

    if status:
        order_items = order_items.filter(order__status=status)

    # =========================
    # COUNTS
    # =========================
    total_orders = order_items.count()

    pending_orders = order_items.filter(
        order__status='pending'
    ).count()

    processing_orders = order_items.filter(
        order__status='processing'
    ).count()

    delivered_orders = order_items.filter(
        order__status='delivered'
    ).count()

    context = {
        "order_items": order_items,

        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "processing_orders": processing_orders,
        "delivered_orders": delivered_orders,
    }

    return render(request, "vendor/orders.html", context)

@login_required
def vendor_earnings(request):

    # =========================
    # ONLY VENDORS
    # =========================
    if request.user.role != "vendor":
        return redirect("home")

    try:
        vendor = request.user.vendor_profile
    except:
        messages.error(request, "Vendor profile not found")
        return redirect("home")

    # =========================
    # ALL ORDER ITEMS
    # =========================
    order_items = OrderItem.objects.filter(
        product__vendor=vendor
    ).select_related("order", "product")

    # =========================
    # TOTAL EARNINGS (PAID ORDERS ONLY)
    # =========================
    total_earnings = order_items.filter(
        order__is_paid=True
    ).aggregate(
        total=Sum("total")
    )["total"] or 0

    # =========================
    # PENDING EARNINGS (NOT PAID YET)
    # =========================
    pending_earnings = order_items.filter(
        order__is_paid=False
    ).aggregate(
        total=Sum("total")
    )["total"] or 0

    # =========================
    # THIS MONTH EARNINGS
    # =========================
    start_month = timezone.now() - timedelta(days=30)

    monthly_earnings = order_items.filter(
        order__is_paid=True,
        order__ordered_at__gte=start_month
    ).aggregate(
        total=Sum("total")
    )["total"] or 0

    # =========================
    # RECENT EARNINGS
    # =========================
    recent_earnings = order_items.filter(
        order__is_paid=True
    ).order_by("-order__ordered_at")[:10]

    context = {
        "total_earnings": total_earnings,
        "pending_earnings": pending_earnings,
        "monthly_earnings": monthly_earnings,
        "recent_earnings": recent_earnings,
    }

    return render(request, "vendor/earnings.html", context)





# =========================================================
# LOGISTICS DASHBOARD
# =========================================================

@login_required
def logistics_dashboard(request):

    deliveries = Logistics.objects.select_related(
        'order',
        'rider'
    ).order_by('-id')[:10]

    total_deliveries = Logistics.objects.count()

    pending_deliveries = Logistics.objects.filter(
        status='pending'
    ).count()

    picked_up_deliveries = Logistics.objects.filter(
        status='picked_up'
    ).count()

    in_transit_deliveries = Logistics.objects.filter(
        status='in_transit'
    ).count()

    delivered_deliveries = Logistics.objects.filter(
        status='delivered'
    ).count()

    total_riders = CustomUser.objects.filter(
        role='logistics'
    ).count()

    today = timezone.now().date()

    today_deliveries = Logistics.objects.filter(
        delivered_at__date=today
    ).count()

    shipping_revenue = Order.objects.aggregate(
        total=Sum('shipping_fee')
    )['total'] or 0

    context = {
        'deliveries': deliveries,

        'total_deliveries': total_deliveries,
        'pending_deliveries': pending_deliveries,
        'picked_up_deliveries': picked_up_deliveries,
        'in_transit_deliveries': in_transit_deliveries,
        'delivered_deliveries': delivered_deliveries,
        'total_riders': total_riders,
        'today_deliveries': today_deliveries,
        'shipping_revenue': shipping_revenue,
    }

    return render(
        request,
        'logistics/dashboard.html',
        context
    )


# =========================================================
# DELIVERY LIST
# =========================================================

@login_required
def delivery_list(request):

    deliveries = Logistics.objects.select_related(
        'order',
        'rider'
    ).order_by('-id')

    status = request.GET.get('status')

    if status:
        deliveries = deliveries.filter(status=status)

    context = {
        'deliveries': deliveries,
    }

    return render(
        request,
        'logistics/delivery_list.html',
        context
    )


# =========================================================
# DELIVERY DETAILS
# =========================================================

@login_required
def delivery_detail(request, tracking_number):

    delivery = get_object_or_404(
        Logistics.objects.select_related(
            'order',
            'rider'
        ),
        tracking_number=tracking_number
    )

    context = {
        'delivery': delivery,
    }

    return render(
        request,
        'logistics/delivery_detail.html',
        context
    )


# =========================================================
# ASSIGN RIDER
# =========================================================

@login_required
def assign_rider(request, tracking_number):

    delivery = get_object_or_404(
        Logistics,
        tracking_number=tracking_number
    )

    riders = CustomUser.objects.filter(role='logistics')

    if request.method == 'POST':

        rider_id = request.POST.get('rider')

        rider = get_object_or_404(
            CustomUser,
            id=rider_id,
            role='logistics'
        )

        delivery.rider = rider
        delivery.save()

        messages.success(request, 'Rider assigned successfully')

        return redirect('delivery_detail', tracking_number=delivery.tracking_number)

    context = {
        'delivery': delivery,
        'riders': riders,
    }

    return render(
        request,
        'logistics/assign_rider.html',
        context
    )


# =========================================================
# UPDATE DELIVERY STATUS
# =========================================================

@login_required
def update_delivery_status(request, tracking_number):

    delivery = get_object_or_404(
        Logistics,
        tracking_number=tracking_number
    )

    if request.method == 'POST':

        status = request.POST.get('status')

        valid_statuses = [s[0] for s in Logistics.DELIVERY_STATUS]

        if status in valid_statuses:

            delivery.status = status

            if status == 'delivered':
                delivery.delivered_at = timezone.now()

                # 🔥 SYNC ORDER STATUS HERE
                delivery.order.status = 'delivered'
                delivery.order.save()

            elif status == 'in_transit':
                delivery.order.status = 'shipped'
                delivery.order.save()

            elif status == 'picked_up':
                delivery.order.status = 'processing'
                delivery.order.save()

            delivery.save()

            messages.success(request, 'Delivery status updated')

        else:
            messages.error(request, 'Invalid status selected')

        return redirect('delivery_detail', tracking_number=tracking_number)

    return render(request, 'logistics/update_status.html', {
        'delivery': delivery,
        'statuses': Logistics.DELIVERY_STATUS,
    })



@login_required
def add_to_cart(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    cart, created = Cart.objects.get_or_create(user=request.user)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        cart_item.quantity += 1
    else:
        cart_item.quantity = 1

    cart_item.save()

    messages.success(request, f"{product.name} added to cart")

    return redirect("cart_view")



@login_required
def cart_view(request):

    cart, created = Cart.objects.get_or_create(user=request.user)

    items = cart.items.select_related("product")

    total = sum(item.total_price for item in items)

    context = {
        "cart": cart,
        "items": items,
        "total": total
    }

    return render(request, "cart/cart.html", context)


@login_required
def remove_from_cart(request, item_id):

    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    item.delete()

    messages.success(request, "Item removed from cart")

    return redirect("cart_view")

@login_required
def update_cart(request, item_id):

    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    action = request.POST.get("action")

    if action == "increase":
        item.quantity += 1

    elif action == "decrease" and item.quantity > 1:
        item.quantity -= 1

    item.save()

    return redirect("cart_view")




def category_products(request, slug):

    category = get_object_or_404(Category, slug=slug)

    # =========================
    # BASE QUERYSET
    # =========================
    products = Product.objects.filter(
        category=category,
        is_available=True
    ).order_by('-created_at')

    # =========================
    # SEARCH FUNCTIONALITY
    # =========================
    query = request.GET.get("q", "")

    if query:
        products = products.filter(
            name__icontains=query
        )

    context = {
        'category': category,
        'products': products,
        'query': query,
    }

    return render(
        request,
        'products/category_products.html',
        context
    )




@login_required
def add_review(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    # prevent duplicate review (optional but recommended)
    existing_review = Review.objects.filter(product=product, user=request.user).first()

    if request.method == 'POST':
        form = ReviewForm(request.POST)

        if form.is_valid():
            if existing_review:
                existing_review.rating = form.cleaned_data['rating']
                existing_review.comment = form.cleaned_data['comment']
                existing_review.save()
            else:
                review = form.save(commit=False)
                review.user = request.user
                review.product = product
                review.save()

            return redirect('product_detail', slug=product.slug)

    else:
        form = ReviewForm(instance=existing_review)

    return render(request, 'reviews/review_form.html', {
        'form': form,
        'product': product
    })


@login_required
def payment_list(request):
    payments = Payment.objects.select_related('order').all().order_by('-created_at')

    # Filters (optional but useful)
    status = request.GET.get('status')
    method = request.GET.get('method')

    if status:
        payments = payments.filter(status=status)

    if method:
        payments = payments.filter(payment_method=method)

    return render(request, "admin/payment_list.html", {
        "payments": payments,
        "status": status,
        "method": method,
    })


@login_required
def notification_list(request):

    notifications = Notification.objects.filter(
        user=request.user
    )

    return render(
        request,
        'core/notifications.html',
        {
            'notifications': notifications
        }
    )


@login_required
def mark_notification_read(request, pk):

    notification = get_object_or_404(
        Notification,
        id=pk,
        user=request.user
    )

    notification.is_read = True
    notification.save()

    return redirect('notifications')


@login_required
def mark_all_notifications_read(request):

    Notification.objects.filter(
        user=request.user,
        is_read=False
    ).update(
        is_read=True
    )

    return redirect('notifications')