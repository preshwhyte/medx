from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import *



# =========================
# USER FORMS
# =========================
class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = (
            'username',
            'email',
            'phone',
            'address',
            
            'profile_image',
            'password1',
            'password2',
        )


class CustomUserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = (
            'username',
            'email',
            'phone',
            'address',
            'profile_image',
        )

# =========================
# VENDOR FORM
# =========================
class VendorProfileForm(forms.ModelForm):
    class Meta:
        model = VendorProfile
        fields = (
            'business_name',
            'cac_number',
            'nafdac_number',
            'business_address',
            'business_logo',
        )

# =========================
# CATEGORY / BRAND FORMS
# =========================

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'image')


class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ('name', 'logo')

# =========================
# PRODUCT FORM
# =========================
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = (
            'category',
            'brand',
            'name',
            'product_type',
            'description',
            'specifications',
            'price',
            'discount_price',
            'stock_quantity',
            'sku',
            'batch_number',
            'expiry_date',
            'requires_prescription',
            'is_available',
            'is_featured',
        )

# =========================
# PRODUCT IMAGE FORM
# =========================
class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ('image',)

# =========================
# CART FORMS
# =========================
class CartItemForm(forms.ModelForm):
    class Meta:
        model = CartItem
        fields = ('product', 'quantity')


# =========================
# ORDER FORMS
# =========================
class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = (
            'full_name',
            'email',
            'phone',
            'address',
        )

# =========================
# ORDER ITEM (optional admin form)
# =========================
class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ('product', 'quantity', 'price')

# =========================
# PAYMENT FORM
# =========================
class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ('payment_method',)

# =========================
# SHIPPING ADDRESS
# =========================
class ShippingAddressForm(forms.ModelForm):
    class Meta:
        model = ShippingAddress
        fields = (
            'full_name',
            'phone',
            'address',
            'city',
            'state',
            'country',
            'default',
        )

# =========================
# REVIEW FORM
# =========================


RATING_CHOICES = [
    (1, "⭐ 1 - Poor"),
    (2, "⭐⭐ 2 - Fair"),
    (3, "⭐⭐⭐ 3 - Good"),
    (4, "⭐⭐⭐⭐ 4 - Very Good"),
    (5, "⭐⭐⭐⭐⭐ 5 - Excellent"),
]


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(choices=RATING_CHOICES, attrs={
                'class': 'form-select'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your experience with this product...'
            }),
        }

    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating < 1 or rating > 5:
            raise forms.ValidationError("Rating must be between 1 and 5.")
        return rating
# =========================
# WISHLIST FORM
# =========================
class WishlistForm(forms.ModelForm):
    class Meta:
        model = Wishlist
        fields = ('product',)

# =========================
# CHAT FORMS
# =========================

class ChatMessageForm(forms.ModelForm):
    class Meta:
        model = ChatMessage
        fields = ('message',)
# =========================
# COUPON FORM
# =========================
class CouponForm(forms.ModelForm):
    class Meta:
        model = Coupon
        fields = (
            'code',
            'discount_percent',
            'valid_from',
            'valid_to',
            'active',
        )

# =========================
# LOGISTICS FORM
# =========================
class LogisticsForm(forms.ModelForm):
    class Meta:
        model = Logistics
        fields = (
            'rider',
            'tracking_number',
            'status',
            'estimated_delivery_date',
        )

# =========================
# CHATBOT LOG (optional admin only)
# =========================
class ChatBotConversationForm(forms.ModelForm):
    class Meta:
        model = ChatBotConversation
        fields = ('question', 'response')