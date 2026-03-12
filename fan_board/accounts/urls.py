from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Регистрация и подтверждение email
    path('register/', views.register, name='register'),
    path('confirm-email/', views.confirm_email, name='confirm_email'),

    # Стандартные URL для входа/выхода (можно оставить и здесь, и в главном urls.py)
    # Но чтобы избежать дублирования, закомментируем их здесь или используем одно место
]

