
from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Product, Category
from django.contrib.auth import login, logout
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from decimal import Decimal
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, WishlistItem
from decimal import Decimal
from django.db import transaction
from .models import Product, Order, OrderItem
from .models import Review, Product
from django.db import models

def home(request):
    products = Product.objects.filter(
        is_active=True,
        stock__gt=0
    ).select_related('category')

    categories = Category.objects.all().order_by('name')

    # Product search
    search_query = request.GET.get('q', '').strip()

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    # Category filter
    category_id = request.GET.get('category', '')

    if category_id.isdigit():
        products = products.filter(category_id=int(category_id))

    # Price sorting
    sort_by = request.GET.get('sort', '')

    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    else:
        products = products.order_by('-created_at')

    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'sort_by': sort_by,
    }

    return render(request, 'store/home.html', context)



def product_detail(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    related_products = Product.objects.filter(
        category=product.category,
        is_active=True,
        stock__gt=0
    ).exclude(id=product.id)[:4]

    reviews = Review.objects.filter(
        product=product
    ).select_related('user')

    average_rating = reviews.aggregate(
        average=models.Avg('rating')
    )['average']

    context = {
        'product': product,
        'related_products': related_products,
        'reviews': reviews,
        'average_rating': average_rating,
    }

    return render(
        request,
        'store/product_detail.html',
        context
    )




def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                'Your Shopverse account has been created!'
            )

            return redirect('profile')
    else:
        form = UserCreationForm()

    return render(
        request,
        'store/signup.html',
        {'form': form}
    )


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            return redirect('profile')
    else:
        form = AuthenticationForm(request)

    return render(
        request,
        'store/login.html',
        {'form': form}
    )


def user_logout(request):
    if request.method == 'POST':
        logout(request)
        return redirect('home')

    return redirect('profile')


@login_required
def profile(request):
    return render(
        request,
        'store/profile.html'
    )



def get_cart(request):
    """Return the cart stored in the current session."""
    return request.session.get('cart', {})


def save_cart(request, cart):
    """Save cart changes in the session."""
    request.session['cart'] = cart
    request.session.modified = True


def cart_detail(request):
    cart = get_cart(request)
    cart_items = []
    subtotal = Decimal('0.00')
    total_quantity = 0

    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(
                id=int(product_id),
                is_active=True
            )
            quantity = int(quantity)
        except (Product.DoesNotExist, ValueError, TypeError):
            continue

        if quantity < 1 or product.stock < 1:
            continue

        quantity = min(quantity, product.stock)
        item_total = product.price * quantity

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'item_total': item_total,
        })

        subtotal += item_total
        total_quantity += quantity

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'total_quantity': total_quantity,
    }

    return render(request, 'store/cart.html', context)


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    if product.stock < 1:
        messages.error(request, 'This product is out of stock.')
        return redirect('cart')

    cart = get_cart(request)
    key = str(product.id)
    current_quantity = int(cart.get(key, 0))

    if current_quantity >= product.stock:
        messages.warning(
            request,
            'You have already added the available stock.'
        )
    else:
        cart[key] = current_quantity + 1
        save_cart(request, cart)
        messages.success(request, 'Product added to your cart!')

    return redirect('cart')


@require_POST
def update_cart(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    cart = get_cart(request)
    key = str(product.id)

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity <= 0:
        cart.pop(key, None)
    elif product.stock <= 0:
        cart.pop(key, None)
        messages.warning(request, 'This product is out of stock.')
    else:
        cart[key] = min(quantity, product.stock)

    save_cart(request, cart)
    return redirect('cart')


@require_POST
def remove_from_cart(request, product_id):
    cart = get_cart(request)
    cart.pop(str(product_id), None)
    save_cart(request, cart)

    messages.success(request, 'Product removed from your cart.')
    return redirect('cart')


@login_required
def wishlist(request):
    items = WishlistItem.objects.filter(
        user=request.user,
        product__is_active=True
    ).select_related('product', 'product__category')

    return render(
        request,
        'store/wishlist.html',
        {'wishlist_items': items}
    )


@login_required
@require_POST
def toggle_wishlist(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    item, created = WishlistItem.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        item.delete()
        messages.info(request, 'Product removed from your wishlist.')
    else:
        messages.success(request, 'Product saved to your wishlist!')

    return redirect(request.POST.get('next') or 'wishlist')


@login_required
def checkout(request):
    cart = request.session.get("cart", {})

    if not cart:
        messages.warning(request, "Your cart is empty.")
        return redirect("cart")

    cart_items = []
    total = Decimal("0.00")

    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(pk=product_id)
            quantity = int(quantity)
        except (Product.DoesNotExist, ValueError, TypeError):
            continue

        if quantity < 1:
            continue

        subtotal = product.price * quantity
        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })
        total += subtotal

    if not cart_items:
        messages.warning(request, "Your cart has no valid products.")
        return redirect("cart")

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        city = request.POST.get("city", "").strip()
        state = request.POST.get("state", "").strip()
        postal_code = request.POST.get("postal_code", "").strip()

        if not all([full_name, phone, address, city, state, postal_code]):
            messages.error(request, "Please fill in every address field.")
            return redirect("checkout")

        if len(phone) < 10 or not postal_code.isdigit() or len(postal_code) != 6:
            messages.error(request, "Enter a valid phone number and 6-digit PIN code.")
            return redirect("checkout")
          

        
        # Check stock before creating the order
        for item in cart_items:
            if item["quantity"] > item["product"].stock:
                messages.error(
                    request,
                    f"Only {item['product'].stock} units of "
                    f"{item['product'].name} are available."
                )
                return redirect("cart")


        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                full_name=full_name,
                phone=phone,
                address=address,
                city=city,
                state=state,
                postal_code=postal_code,
                total_amount=total,
                status="confirmed",
                payment_status="pending",
            )

            for item in cart_items:
                
                item["product"].stock -= item["quantity"]
                item["product"].save(update_fields=["stock"])

                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    product_name=item["product"].name,
                    price=item["product"].price,
                    quantity=item["quantity"],
                )

        request.session["cart"] = {}
        request.session.modified = True

        return redirect("demo_payment", order_id=order.pk)

    return render(request, "store/checkout.html", {
        "cart_items": cart_items,
        "total": total,
    })


@login_required
def demo_payment(request, order_id):
    order = Order.objects.filter(
        pk=order_id,
        user=request.user,
    ).first()

    if order is None:
        messages.error(request, "Order not found.")
        return redirect("my_orders")

    if request.method == "POST" and order.payment_status == "pending":
        action = request.POST.get("action")

        if action == "success":
            order.payment_status = "paid"
            order.save(update_fields=["payment_status"])
            messages.success(request, "Demo payment successful!")
            return redirect("order_success", order_id=order.pk)

        if action == "fail":
            order.payment_status = "failed"
            order.save(update_fields=["payment_status"])
            messages.warning(request, "Demo payment failed. No money was charged.")
            return redirect("my_orders")

    return render(request, "store/demo_payment.html", {"order": order})


@login_required
def order_success(request, order_id):
    order = Order.objects.filter(
        pk=order_id,
        user=request.user,
        payment_status="paid",
    ).first()

    if order is None:
        return redirect("my_orders")

    return render(request, "store/order_success.html", {"order": order})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "store/my_orders.html", {"orders": orders})


@login_required
@require_POST
def cancel_order(request, order_id):
    with transaction.atomic():
        order = Order.objects.select_for_update().filter(
            id=order_id,
            user=request.user
        ).first()

        if order is None:
            messages.error(request, "Order not found.")
            return redirect("my_orders")

        if order.status != "pending":
            messages.error(
                request,
                "Only pending orders can be cancelled."
            )
            return redirect("my_orders")

        if order.payment_status == "paid":
            messages.error(
                request,
                "This order has been paid. Refund handling is required before cancellation."
            )
            return redirect("my_orders")

        for item in order.items.select_related("product"):
            product = item.product
            product.stock += item.quantity
            product.save(update_fields=["stock"])

        order.status = "cancelled"
        order.save(update_fields=["status"])

    messages.success(request, "Order cancelled successfully.")
    return redirect("my_orders")






@login_required
def order_detail(request, order_id):
    order = Order.objects.filter(
        pk=order_id,
        user=request.user,
    ).prefetch_related("items").first()

    if order is None:
        messages.error(request, "Order not found.")
        return redirect("my_orders")

    return render(
        request,
        "store/order_detail.html",
        {"order": order},
    )




@login_required
@require_POST
def add_review(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    rating = request.POST.get("rating", "")
    comment = request.POST.get("comment", "").strip()

    try:
        rating = int(rating)
    except (TypeError, ValueError):
        messages.error(request, "Please select a valid star rating.")
        return redirect("product_detail", product_id=product.id)

    if rating < 1 or rating > 5:
        messages.error(request, "Rating must be between 1 and 5.")
        return redirect("product_detail", product_id=product.id)

    if len(comment) > 1000:
        messages.error(request, "Review must be under 1000 characters.")
        return redirect("product_detail", product_id=product.id)

    _, created = Review.objects.update_or_create(
        user=request.user,
        product=product,
        defaults={
            "rating": rating,
            "comment": comment,
        }
    )

    if created:
        messages.success(request, "Your review has been submitted!")
    else:
        messages.success(request, "Your review has been updated!")

    return redirect("product_detail", product_id=product.id)
