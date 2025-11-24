import json
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponseNotAllowed
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt

from .forms import RegisterForm, LoginForm
from .models import User, Product, Order, AuthToken


# ----------------------- HELPERS -----------------------

def get_cart(request):
    return request.session.get('cart', [])


@login_required
def user_dashboard(request):
    return render(request, 'store/dashboard_user.html')






def save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True

@login_required
def user_orders_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-date')
    return render(request, 'store/user_orders.html', {'orders': orders})



def calculate_cart_total(cart):
    total = Decimal('0.00')
    for item in cart:
        total += Decimal(item['price']) * int(item['qty'])
    return total

@login_required
def place_order_view(request):
    cart = get_cart(request)
    if not cart:
        messages.warning(request, 'Cart is empty.')
        return redirect('cart')

    total = calculate_cart_total(cart)

    Order.objects.create(
        user=request.user,
        products_json=json.dumps(cart),
        total=total
    )

    # CLEAR ONLY CART – NOT PRODUCTS
    save_cart(request, [])

    messages.success(request, 'Order placed successfully.')
    return redirect('product_list')   # BACK TO HOME PAGE




def is_admin(user):
    return user.is_authenticated and user.role == 'admin'


def get_token_user(request):
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Token '):
        key = auth_header.split(' ', 1)[1]
        try:
            token = AuthToken.objects.select_related('user').get(key=key)
            return token.user
        except AuthToken.DoesNotExist:
            return None
    return None


# -------------------- AUTH (HTML) ---------------------

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful. Please login.')
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'store/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('admin_dashboard')
        return redirect('product_list')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.role == 'admin':
                return redirect('admin_dashboard')
            return redirect('product_list')
    else:
        form = LoginForm()
    return render(request, 'store/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# -------------------- USER MODULE ---------------------

@login_required
def product_list_view(request):
    products = Product.objects.all().order_by('-id')
    return render(request, 'store/product_list.html', {'products': products})


@login_required
def cart_view(request):
    cart = get_cart(request)
    total = calculate_cart_total(cart)
    return render(request, 'store/cart.html', {'cart': cart, 'total': total})


@login_required
def cart_add_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)

    for item in cart:
        if item['product_id'] == product.id:
            item['qty'] += 1
            break
    else:
        cart.append({
            'product_id': product.id,
            'name': product.name,
            'price': str(product.price),
            'qty': 1
        })

    save_cart(request, cart)
    messages.success(request, f"{product.name} added to cart.")
    return redirect('product_list')


@login_required
def cart_remove_view(request, item_index):
    cart = get_cart(request)
    if 0 <= item_index < len(cart):
        cart.pop(item_index)
        save_cart(request, cart)
        messages.success(request, "Item removed from cart.")
    return redirect('cart')



@login_required
def place_order_view(request):
    cart = get_cart(request)
    if not cart:
        messages.warning(request, "Your cart is empty.")
        return redirect("cart")

    total = calculate_cart_total(cart)
    Order.objects.create(
        user=request.user,
        products_json=json.dumps(cart),
        total=total
    )
    save_cart(request, [])
    messages.success(request, "Order placed successfully!")
    return redirect("my_orders")


# -------------------- ADMIN AUTH ----------------------

def admin_login_view(request):
    if request.user.is_authenticated and request.user.role == 'admin':
        return redirect('admin_dashboard')

    if request.method == 'POST':
        username = request.POST.get("username").strip()
        password = request.POST.get("password").strip()

        user = authenticate(request, username=username, password=password)
        if user and user.role == 'admin':
            login(request, user)
            return redirect('admin_dashboard')
        messages.error(request, "Invalid admin credentials.")

    return render(request, 'store/admin_login.html')


# -------------------- ADMIN DASHBOARD -----------------

@user_passes_test(is_admin)
def admin_dashboard(request):
    return render(request, "store/dashboard_admin.html", {
        "total_products": Product.objects.count(),
        "total_orders": Order.objects.count(),
        "pending": Order.objects.filter(status="Pending").count(),
        "shipped": Order.objects.filter(status="Shipped").count(),
    })


# ---------------- ADMIN PRODUCT CRUD -------------------

@user_passes_test(is_admin)
def admin_products(request):
    products = Product.objects.all().order_by("-id")
    return render(request, "store/admin_products.html", {"products": products})


@user_passes_test(is_admin)
def admin_product_add(request):
    if request.method == "POST":
        Product.objects.create(
            name=request.POST["name"],
            price=request.POST["price"],
            description=request.POST["description"],
            image=request.POST["image"],
        )
        messages.success(request, "Product added successfully.")
        return redirect("admin_products")

    return render(request, "store/admin_product_form.html")


@user_passes_test(is_admin)
def admin_product_edit(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        product.name = request.POST["name"]
        product.price = request.POST["price"]
        product.description = request.POST["description"]
        product.image = request.POST["image"]
        product.save()
        messages.success(request, "Product updated.")
        return redirect("admin_products")

    return render(request, "store/admin_product_form.html", {"product": product})


@user_passes_test(is_admin)
def admin_product_delete(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.delete()
    messages.success(request, "Product deleted.")
    return redirect("admin_products")


# -------------------- ADMIN ORDERS ---------------------

@user_passes_test(is_admin)
def admin_orders_view(request):
    orders = Order.objects.select_related("user").order_by("-date")
    return render(request, "store/admin_orders.html", {
        "orders": orders,
        "status_choices": Order.STATUS_CHOICES
    })


@user_passes_test(is_admin)
def admin_update_order_status_view(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == "POST":
        status = request.POST.get("status")
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save()
            messages.success(request, "Order status updated.")
    return redirect("admin_orders")


# -------------------- API (Synopsys) -------------------

@csrf_exempt
def api_register(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    try:
        data = json.loads(request.body)
    except:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()

    if User.objects.filter(email=email).exists():
        return JsonResponse({"error": "Email already exists"}, status=400)

    user = User.objects.create_user(
        username=email,
        email=email,
        first_name=name,
        password=password,
        role="user"
    )
    return JsonResponse({"message": "User registered", "userId": user.id})


@csrf_exempt
def api_login(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    try:
        data = json.loads(request.body)
    except:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()

    try:
        user_obj = User.objects.get(email=email)
    except:
        return JsonResponse({"error": "Invalid credentials"}, status=400)

    user = authenticate(request, username=user_obj.username, password=password)
    if not user:
        return JsonResponse({"error": "Invalid credentials"}, status=400)

    token = AuthToken.create_token(user)
    return JsonResponse({"message": "Login success", "token": token.key, "role": user.role})


def api_products(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    data = [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "price": float(p.price),
            "image": p.image
        }
        for p in Product.objects.all()
    ]
    return JsonResponse(data, safe=False)


@csrf_exempt
def api_cart_add(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    try:
        data = json.loads(request.body)
    except:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    product_id = data.get("productId")
    qty = int(data.get("qty", 1))

    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)

    for item in cart:
        if item["product_id"] == product.id:
            item["qty"] += qty
            break
    else:
        cart.append({
            "product_id": product.id,
            "name": product.name,
            "price": str(product.price),
            "qty": qty
        })

    save_cart(request, cart)
    return JsonResponse({"message": "Added", "cart": cart})


@csrf_exempt
def api_cart_remove(request, item_index):
    if request.method != "DELETE":
        return HttpResponseNotAllowed(["DELETE"])

    cart = get_cart(request)
    if 0 <= item_index < len(cart):
        cart.pop(item_index)
        save_cart(request, cart)
        return JsonResponse({"message": "Removed", "cart": cart})

    return JsonResponse({"error": "Invalid index"}, status=400)


@csrf_exempt
def api_orders_place(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    user = get_token_user(request)
    if not user:
        return JsonResponse({"error": "Auth required"}, status=401)

    cart = get_cart(request)
    if not cart:
        return JsonResponse({"error": "Cart empty"}, status=400)

    total = calculate_cart_total(cart)

    order = Order.objects.create(
        user=user,
        products_json=json.dumps(cart),
        total=total
    )
    save_cart(request, [])

    return JsonResponse({"message": "Order placed", "orderId": order.id})


@csrf_exempt
def api_admin_orders(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    user = get_token_user(request)
    if not user or user.role != "admin":
        return JsonResponse({"error": "Admin only"}, status=403)

    orders = Order.objects.select_related("user").order_by("-date")

    data = [
        {
            "id": o.id,
            "customer": o.user.first_name,
            "total": float(o.total),
            "date": o.date.isoformat(),
            "status": o.status
        }
        for o in orders
    ]

    return JsonResponse(data, safe=False)


@csrf_exempt
def api_admin_update_order(request, order_id):
    if request.method != "PATCH":
        return HttpResponseNotAllowed(["PATCH"])

    user = get_token_user(request)
    if not user or user.role != "admin":
        return JsonResponse({"error": "Admin only"}, status=403)

    try:
        data = json.loads(request.body)
    except:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    status = data.get("status")
    if status not in dict(Order.STATUS_CHOICES):
        return JsonResponse({"error": "Invalid status"}, status=400)

    order = get_object_or_404(Order, id=order_id)
    order.status = status
    order.save()

    return JsonResponse({"message": "Updated"})


@login_required
def my_orders_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-date')

    # Convert products_json → Python list
    for order in orders:
        order.items = json.loads(order.products_json)

    return render(request, "store/my_orders.html", {"orders": orders})
