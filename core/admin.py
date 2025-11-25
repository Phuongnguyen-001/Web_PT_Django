from django.contrib import admin
from .models import PersonalTrainer, Schedule
from .models import Product
from .models import PersonalTrainer, Schedule, Product, Order, OrderItem

@admin.register(PersonalTrainer)
class PersonalTrainerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone')

@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('pt', 'customer_name_snapshot', 'booking_time')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'image')
# 1. Tạo bảng phụ để hiển thị sản phẩm bên trong đơn hàng
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product'] # Giúp chọn sản phẩm nhanh hơn nếu có nhiều sp
    extra = 0 # Không hiện dòng trống thừa

# 2. Đăng ký bảng Order chính
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # Các cột sẽ hiện ra ngoài danh sách
    list_display = ('id', 'full_name', 'phone', 'address', 'formatted_total', 'created_at')
    
    # Bộ lọc bên phải (Lọc theo ngày tạo)
    list_filter = ('created_at',)
    
    # Thanh tìm kiếm (Tìm theo tên hoặc SĐT)
    search_fields = ('full_name', 'phone', 'address')
    
    # Nhúng bảng sản phẩm vào trong chi tiết đơn hàng
    inlines = [OrderItemInline]

    # Hàm hiển thị tiền đẹp có dấu phẩy
    def formatted_total(self, obj):
        return "{:,.0f} đ".format(obj.total_amount)
    formatted_total.short_description = 'Tổng tiền'