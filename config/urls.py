from django.contrib import admin
from django.urls import path
from core import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # 1. Landing Page
    path('', views.welcome, name='welcome'),
    
    # 2. Portal (Selection Screen)
    path('portal/', views.home, name='home'),
    
    # 3. Auth
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # 4. Features
    path('sell/', views.sell_page, name='sell'),
    path('buy/', views.buyer_page, name='buy'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)