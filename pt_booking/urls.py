from django.contrib import admin
from django.urls import path, include
from django.conf import settings             # <--- Phải có dòng này
from django.conf.urls.static import static   # <--- Phải có dòng này

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')), 
    path('', include('core.urls')),
]

# --- ĐOẠN MÃ BẮT BUỘC ĐỂ HIỆN ẢNH (Kiểm tra kỹ đoạn này) ---
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)