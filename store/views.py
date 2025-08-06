from django.core.paginator import Paginator

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Product

# ✅ Home Page with Product Listings (already done)
@login_required
def home(request):
    products = Product.objects.all()
    return render(request, 'store/home.html', {'products': products})

# ✅ Product Detail Page
@login_required
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'store/product_detail.html', {'product': product})

# ✅ Add to Cart (using session)
@login_required
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    quantity = int(request.POST.get('quantity', 1))  # ✅ support quantity
    cart[str(product_id)] = cart.get(str(product_id), 0) + quantity
    request.session['cart'] = cart
    return redirect('view_cart')


# ✅ View Cart Page
@login_required
def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0
    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, id=product_id)
        item_total = product.price * quantity
        total_price += item_total
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'item_total': item_total
        })
    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import render, redirect

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log the user in after signup
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'store/signup.html', {'form': form})
from django.shortcuts import redirect

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
        request.session['cart'] = cart  # Save changes
    return redirect('view_cart')

from .models import Order, OrderItem

from .forms import ShippingAddressForm

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('view_cart')

    if request.method == 'POST':
        form = ShippingAddressForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                address=form.cleaned_data['address'],
                city=form.cleaned_data['city'],
                postal_code=form.cleaned_data['postal_code'],
                country=form.cleaned_data['country']
            )

            for product_id, quantity in cart.items():
                product = get_object_or_404(Product, pk=product_id)
                OrderItem.objects.create(order=order, product=product, quantity=quantity)

            request.session['cart'] = {}
            return redirect('order_receipt', order_id=order.id)
    else:
        form = ShippingAddressForm()

    return render(request, 'store/checkout.html', {'form': form})

from .models import Order, OrderItem
from django.contrib.auth.decorators import login_required

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})
from django.contrib.auth.decorators import login_required

@login_required
def order_success(request):
    return render(request, 'store/order_success.html')
from .models import Order
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def order_success(request):
    last_order = Order.objects.filter(user=request.user).order_by('-created_at').first()
    return render(request, 'store/order_success.html', {'order': last_order})
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Order, OrderItem

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')

    orders_data = []
    for order in orders:
        items = OrderItem.objects.filter(order=order)
        total = sum(item.product.price * item.quantity for item in items)
        orders_data.append({
            'order': order,
            'items': items,
            'total': total
        })

    return render(request, 'store/order_history.html', {
        'orders_data': orders_data
    })


@login_required
def order_receipt(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    items = OrderItem.objects.filter(order=order)
    total = sum(item.product.price * item.quantity for item in items)

    return render(request, 'store/order_receipt.html', {
        'order': order,
        'items': items,
        'total': total
    })
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import UserProfile, Order
from .forms import UserProfileForm

@login_required
def profile_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    orders = Order.objects.filter(user=request.user).order_by('-created_at')[:5]  # show recent 5 orders

    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')  # or use 'request.path'
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'store/profile.html', {
        'form': form,
        'orders': orders
    })

from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render

@login_required
def user_profile(request):
    return render(request, 'store/profile.html', {
        'user': request.user
    })
@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'store/profile.html', {'form': form})

from .models import Product, Category
def home(request):
    query = request.GET.get('q', '')
    category_id = request.GET.get('category')

    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    if category_id:
        products = products.filter(category_id=category_id)

    categories = Category.objects.all()

    return render(request, 'store/home.html', {
        'products': products,
        'categories': categories,
    })
from .models import Product, Category

def home(request):
    category_id = request.GET.get('category')
    categories = Category.objects.all()

    if category_id:
        products = Product.objects.filter(category_id=category_id)
    else:
        products = Product.objects.all()

    return render(request, 'store/home.html', {
        'products': products,
        'categories': categories
    })
from .models import Product, Category
from django.db.models import Q

@login_required
def home(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    # 🔍 Search
    query = request.GET.get('q')
    if query:
        products = products.filter(name__icontains=query)

    # 🏷️ Filter by Category
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    # 🔄 Sort Logic
    sort_by = request.GET.get('sort_by')
    if sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    elif sort_by == 'name_asc':
        products = products.order_by('name')
    elif sort_by == 'name_desc':
        products = products.order_by('-name')

    paginator = Paginator(products, 6)  # Show 6 products per page
     
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'store/home.html', {
        'page_obj': page_obj,
        'categories': categories,
        'request': request
    })

    return render(request, 'store/home.html', {
        'products': products,
        'categories': categories,
        'request': request
    })
from django.core.paginator import Paginator
from django.shortcuts import render
from .models import Product

def home(request):
    products = Product.objects.all()

    # Apply pagination
    paginator = Paginator(products, 6)  # 6 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'store/home.html', {
        'products': page_obj
    })

from .forms import ProductReviewForm
from .models import ProductReview

@login_required
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = product.reviews.all().order_by('-created_at')
    form = ProductReviewForm()

    if request.method == 'POST':
        form = ProductReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            return redirect('product_detail', product_id=product.id)
    else:
        form = ProductReviewForm()


    return render(request, 'store/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'form': form
    })
from .models import Wishlist, Product
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404, render

@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    return redirect('wishlist')

@login_required
def remove_from_wishlist(request, product_id):
    Wishlist.objects.filter(user=request.user, product_id=product_id).delete()
    return redirect('wishlist')

@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user)
    return render(request, 'store/wishlist.html', {'wishlist_items': wishlist_items})
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .models import Product, Wishlist

@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    return redirect('wishlist')

@login_required
def remove_from_wishlist(request, product_id):
    Wishlist.objects.filter(user=request.user, product_id=product_id).delete()
    return redirect('wishlist')

@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user)
    return render(request, 'store/wishlist.html', {'wishlist_items': wishlist_items})

from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Order

@login_required
def delete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    orders = Order.objects.filter(user=request.user, is_deleted=False).order_by('-created_at')

    order.is_deleted = True
    order.save()
    return redirect('order_history')


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user, is_deleted=False).order_by('-created_at')
    orders_data = []

    for order in orders:
        items = OrderItem.objects.filter(order=order)
        total = sum(item.product.price * item.quantity for item in items)
        orders_data.append({
            'order': order,
            'items': items,
            'total': total
        })

    return render(request, 'store/order_history.html', {'orders_data': orders_data})


def order_success(request):  
    return render(request, 'order_success.html')  


from django.shortcuts import render, redirect
from .models import Order  # Replace with your actual order model

def checkout(request):
    if request.method == 'POST':
        # Dummy example — replace with your real logic
        name = request.POST.get('name')
        address = request.POST.get('address')

        if name and address:
            order = Order.objects.create(
                customer_name=name,
                shipping_address=address
            )
            return redirect('order_success')  # ✅ redirect to avoid repeated POSTs

    return render(request, 'store/checkout.html')
