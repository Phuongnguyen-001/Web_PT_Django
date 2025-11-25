from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

from .models import PersonalTrainer, Schedule, Product, Order, OrderItem
from .forms import BookingForm, OrderForm
from django.db.models import Q
from unidecode import unidecode
# --- 1. TRANG CHỦ & AUTH ---

def home(request):
    # Lấy 3 PT đầu tiên để hiện ở trang chủ
    featured_pts = PersonalTrainer.objects.all()[:3]
    # Lấy 4 sản phẩm đầu tiên
    featured_products = Product.objects.all()[:4]
    
    return render(request, 'core/home.html', {
        'featured_pts': featured_pts,
        'featured_products': featured_products
    })

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Tùy chọn: Tự động đăng nhập sau khi đăng ký
            # login(request, user)
            messages.success(request, 'Đăng ký thành công! Bây giờ bạn có thể đăng nhập.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

# --- 2. HUẤN LUYỆN VIÊN & ĐẶT LỊCH ---

@login_required
def pt_list(request):
    query = request.GET.get('q') # Lấy từ khóa người dùng nhập trên thanh địa chỉ
    
    if query:
        # Tìm theo Tên PT HOẶC Giới thiệu (bio)
        # icontains: Tìm gần đúng, không phân biệt hoa thường
        pts = PersonalTrainer.objects.filter(
            Q(full_name__icontains=query) | 
            Q(bio__icontains=query)
        )
    else:
        pts = PersonalTrainer.objects.all()
        
    return render(request, 'core/pt_list.html', {'pts': pts, 'query': query})

@login_required
def book_pt(request, pt_id):
    pt = get_object_or_404(PersonalTrainer, id=pt_id)
    
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            
            # Kiểm tra trùng lịch
            if Schedule.objects.filter(pt=pt, booking_time=data['booking_time']).exists():
                messages.error(request, "Giờ này đã có người đặt rồi! Vui lòng chọn khung giờ khác.")
                return render(request, 'core/booking_form.html', {'form': form, 'pt': pt})

            try:
                # Lưu lịch
                Schedule.objects.create(
                    customer=request.user,
                    pt=pt,
                    booking_time=data['booking_time'],
                    customer_name_snapshot=data['customer_name'],
                    customer_phone_snapshot=data['customer_phone']
                )
                
                # Gửi mail
                subject = f"Lịch hẹn mới từ {data['customer_name']}"
                message = f"Khách: {data['customer_name']} - SĐT: {data['customer_phone']} - Giờ: {data['booking_time']}"
                send_mail(subject, message, settings.EMAIL_HOST_USER, [pt.email])
                
                messages.success(request, "Đặt lịch thành công! Đã gửi email xác nhận.")
                return redirect('pt_list')
            except Exception as e:
                messages.error(request, f"Lỗi: {e}")
    else:
        initial = {'customer_name': request.user.username}
        form = BookingForm(initial=initial)

    return render(request, 'core/booking_form.html', {'form': form, 'pt': pt})

@login_required
def my_bookings(request):
    schedules = Schedule.objects.filter(customer=request.user).order_by('-booking_time')
    now = timezone.now()
    upcoming = schedules.filter(booking_time__gte=now).order_by('booking_time')
    past = schedules.filter(booking_time__lt=now).order_by('-booking_time')
    
    return render(request, 'core/my_bookings.html', {
        'upcoming': upcoming,
        'past': past
    })

# --- 3. CỬA HÀNG & GIỎ HÀNG ---
# ...

def product_list(request):
    # 1. Lấy tham số từ URL
    query = request.GET.get('q')
    sort_by = request.GET.get('sort') # Lấy yêu cầu sắp xếp (nếu có)
    
    products = Product.objects.all()
    
    # --- PHẦN TÌM KIẾM (GIỮ NGUYÊN CODE CŨ CỦA BẠN) ---
    if query:
        query_unsign = unidecode(query).lower()
        filtered_products = []
        for product in products:
            product_name_unsign = unidecode(product.name).lower()
            if query_unsign in product_name_unsign:
                filtered_products.append(product)
        
        products = filtered_products # Lúc này products đã biến thành một LIST (không còn là QuerySet)

    # --- PHẦN SẮP XẾP (MỚI THÊM) ---
    # Vì products có thể là List (nếu đã tìm kiếm) hoặc QuerySet (nếu chưa tìm),
    # ta dùng hàm sorted() của Python để cân được cả 2 trường hợp.
    
    if sort_by == 'price_asc':
        # Sắp xếp giá tăng dần
        products = sorted(products, key=lambda x: x.price)
        
    elif sort_by == 'price_desc':
        # Sắp xếp giá giảm dần (reverse=True)
        products = sorted(products, key=lambda x: x.price, reverse=True)

    # Trả về template kèm biến sort_by để giữ trạng thái cho thẻ select
    return render(request, 'core/product_list.html', {
        'products': products, 
        'query': query,
        'sort_by': sort_by 
    })

def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    str_id = str(product_id)
    
    if str_id in cart:
        cart[str_id] += 1
    else:
        cart[str_id] = 1
    
    request.session['cart'] = cart
    return redirect('product_list')

def cart_detail(request):
    cart = request.session.get('cart', {})
    items = []
    total_price = 0
    
    if cart:
        products = Product.objects.filter(id__in=cart.keys())
        for product in products:
            quantity = cart[str(product.id)]
            total = quantity * product.price
            
            items.append({
                'product': product,
                'quantity': quantity,
                'total': "{:,.0f}".format(total)
            })
            total_price += total

    return render(request, 'core/cart_detail.html', {
        'items': items,
        'total_price': "{:,.0f}".format(total_price)
    })

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    str_id = str(product_id)
    
    if str_id in cart:
        del cart[str_id]
        request.session['cart'] = cart
        
    return redirect('cart_detail')

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.warning(request, "Giỏ hàng trống!")
        return redirect('product_list')

    # Tính tổng tiền lại một lần nữa để lưu vào DB
    total_price = 0
    cart_items = []
    products = Product.objects.filter(id__in=cart.keys())
    
    for product in products:
        qty = cart[str(product.id)]
        total = product.price * qty
        total_price += total
        # Lưu item tạm để hiển thị và lưu DB
        cart_items.append({
            'product': product, 
            'qty': qty, 
            'total': "{:,.0f}".format(total) 
        })

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            # 1. Lưu đơn hàng
            order = Order.objects.create(
                customer=request.user,
                full_name=form.cleaned_data['full_name'],
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
                total_amount=total_price
            )
            
            # 2. Lưu chi tiết sản phẩm
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['product'].price,
                    quantity=item['qty']
                )
            
            # 3. Xóa giỏ hàng & Thông báo
            del request.session['cart']
            messages.success(request, "Đặt hàng thành công! Chúng tôi sẽ liên hệ sớm.")
            return redirect('order_success')
            
    else:
        initial_data = {'full_name': request.user.last_name + " " + request.user.first_name}
        form = OrderForm(initial=initial_data)

    return render(request, 'core/checkout.html', {
        'form': form,
        'cart_items': cart_items,
        'total_price': "{:,.0f}".format(total_price)
    })

def order_success(request):
    return render(request, 'core/order_success.html')

# --- 4. TÍNH NĂNG MỞ RỘNG (BMI & AI) ---

def bmi_calculator(request):
    return render(request, 'core/bmi_calculator.html')

def ai_chat(request):
    return render(request, 'core/ai_chat.html')