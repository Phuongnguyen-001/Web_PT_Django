from django import forms

class BookingForm(forms.Form):
    customer_name = forms.CharField(label="Tên của bạn", widget=forms.TextInput(attrs={'class': 'form-control'}))
    customer_phone = forms.CharField(label="Số điện thoại", widget=forms.TextInput(attrs={'class': 'form-control'}))
    booking_time = forms.DateTimeField(
        label="Chọn giờ hẹn",
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'})
    )
class OrderForm(forms.Form):
    full_name = forms.CharField(label="Họ và tên", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập họ tên...'}))
    phone = forms.CharField(label="Số điện thoại", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập SĐT...'}))
    address = forms.CharField(label="Địa chỉ nhận hàng", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Số nhà, đường, quận...'}))