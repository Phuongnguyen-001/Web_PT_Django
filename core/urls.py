from django.urls import path
from . import views

urlpatterns = [
    path('', views.pt_list, name='pt_list'),
    path('book/<int:pt_id>/', views.book_pt, name='book_pt'),
    
    # --- THÊM DÒNG NÀY ĐỂ SỬA LỖI ---
    path('register/', views.register_view, name='register'),
    # --------------------------------
]
urlpatterns = [
    # --- TRANG CHỦ (LANDING PAGE) ---
    # Đường dẫn trống '' sẽ trỏ về trang home giới thiệu (Banner)
    path('', views.home, name='home'),
    
    # --- DANH SÁCH PT ---
    # Chuyển danh sách PT sang đường dẫn 'trainers/'
    path('trainers/', views.pt_list, name='pt_list'),
    
    # --- CÁC CHỨC NĂNG KHÁC (GIỮ NGUYÊN) ---
    path('book/<int:pt_id>/', views.book_pt, name='book_pt'),
    path('register/', views.register_view, name='register'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    
    # --- SHOP & GIỎ HÀNG ---
    path('shop/', views.product_list, name='product_list'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('bmi/', views.bmi_calculator, name='bmi_calculator'),
    path('chat/', views.ai_chat, name='ai_chat'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-success/', views.order_success, name='order_success'),
]
