from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import random
from .models import Profile
from .forms import UserRegisterForm, EmailConfirmForm


def register(request):
    """Регистрация нового пользователя"""
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            # Создаем пользователя
            user = form.save(commit=False)
            user.is_active = False  # Делаем неактивным до подтверждения email
            user.save()

            # Генерируем код подтверждения
            confirmation_code = str(random.randint(100000, 999999))

            # Создаем профиль с кодом подтверждения
            Profile.objects.create(
                user=user,
                confirmation_code=confirmation_code,
                email_verified=False
            )

            # Отправляем код на email (пока в консоль)
            send_mail(
                'Код подтверждения регистрации',
                f'Ваш код подтверждения: {confirmation_code}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )

            # Сохраняем email в сессии для следующего шага
            request.session['registration_email'] = user.email

            messages.success(request, 'На ваш email отправлен код подтверждения')
            return redirect('confirm_email')
    else:
        form = UserRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def confirm_email(request):
    """Подтверждение email по коду"""
    email = request.session.get('registration_email')

    if not email:
        messages.error(request, 'Сессия истекла. Начните регистрацию заново.')
        return redirect('register')

    if request.method == 'POST':
        form = EmailConfirmForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']

            try:
                user = User.objects.get(email=email, profile__confirmation_code=code)

                # Активируем пользователя
                user.is_active = True
                user.save()

                # Обновляем профиль
                profile = user.profile
                profile.email_verified = True
                profile.confirmation_code = None
                profile.save()

                # Авторизуем пользователя
                login(request, user)

                # Очищаем сессию
                del request.session['registration_email']

                messages.success(request, 'Email успешно подтвержден! Добро пожаловать!')
                return redirect('announcement_list')

            except User.DoesNotExist:
                messages.error(request, 'Неверный код подтверждения')
    else:
        form = EmailConfirmForm()

    return render(request, 'accounts/confirm_email.html', {'form': form})