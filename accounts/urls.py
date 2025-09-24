from django.urls import path
from accounts import views

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('home/', views.home, name='home'),
    path('logout/', views.user_logout, name='logout'),
    path('api/holidays/', views.api_holidays, name='api_holidays'),  # internal API
]
