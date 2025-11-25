from django.db import models
from django.contrib.auth.models import User

class PersonalTrainer(models.Model):
    full_name = models.CharField(max_length=100, verbose_name="Tên PT")
    email = models.EmailField(verbose_name="Email nhận thông báo")
    phone = models.CharField(max_length=20, blank=True, verbose_name="SĐT PT")
    bio = models.TextField(blank=True, verbose_name="Giới thiệu")
    avatar = models.ImageField(upload_to='pt_avatars/', null=True, blank=True, verbose_name="Ảnh đại diện")
    def __str__(self):
        return self.full_name

class Schedule(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Khách hàng")
    pt = models.ForeignKey(PersonalTrainer, on_delete=models.CASCADE, verbose_name="PT")
    booking_time = models.DateTimeField(verbose_name="Thời gian hẹn")
    
    # Thông tin khách lúc đặt (để gửi mail)
    customer_name_snapshot = models.CharField(max_length=100, verbose_name="Tên khách")
    customer_phone_snapshot = models.CharField(max_length=20, verbose_name="SĐT khách")
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-booking_time']
        unique_together = ('pt', 'booking_time') # Chặn đặt trùng giờ

    def __str__(self):
        return f"Lịch hẹn: {self.pt.full_name} - {self.booking_time}"

class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="Tên sản phẩm")
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="Giá (VNĐ)")
    image = models.ImageField(upload_to='products/', verbose_name="Ảnh sản phẩm")
    description = models.TextField(blank=True, verbose_name="Mô tả ngắn")
    
    def __str__(self):
        return self.name
        
    # Hàm format giá tiền cho đẹp (VD: 500,000)
    def formatted_price(self):
        return "{:,.0f}".format(self.price)
# ... (Các class cũ giữ nguyên)

class Order(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=100, verbose_name="Họ tên")
    phone = models.CharField(max_length=20, verbose_name="Số điện thoại")
    address = models.CharField(max_length=255, verbose_name="Địa chỉ giao hàng")
    total_amount = models.DecimalField(max_digits=12, decimal_places=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Đơn hàng #{self.id} - {self.full_name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=0)
    quantity = models.IntegerField(default=1)

    def get_total(self):
        return self.price * self.quantity