from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from .models import Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False


class CustomUserAdmin(UserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_email_verified')

    def get_email_verified(self, obj):
        return obj.profile.email_verified if hasattr(obj, 'profile') else False

    get_email_verified.short_description = 'Email подтвержден'
    get_email_verified.boolean = True


# Перерегистрируем User модель с нашим кастомным админом
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)