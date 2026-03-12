from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    """Профиль пользователя для хранения кода подтверждения"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    email_verified = models.BooleanField(default=False, verbose_name='Email подтвержден')
    confirmation_code = models.CharField(max_length=6, blank=True, null=True, verbose_name='Код подтверждения') # Можно хранить и хеш кода, но для простоты - код

    def __str__(self):
        return f'Профиль {self.user.username}'

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'