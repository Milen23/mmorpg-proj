from django.db import models

# Create your models here.
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
import os





# Твой список категорий
CATEGORY_CHOICES = [
    ('tanks', 'Танки'),
    ('healers', 'Хилы'),
    ('dd', 'ДД'),
    ('merchants', 'Торговцы'),
    ('guildmasters', 'Гилдмастеры'),
    ('questgivers', 'Квестгиверы'),
    ('blacksmiths', 'Кузнецы'),
    ('leatherworkers', 'Кожевники'),
    ('alchemists', 'Зельевары'),
    ('spellmasters', 'Мастера заклинаний'),
]

class Announcement(models.Model):
    """Объявление"""
    title = models.CharField(max_length=255, verbose_name='Заголовок')
    content = models.TextField(verbose_name='Текст объявления') # Здесь будет HTML с картинками/видео
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, verbose_name='Категория')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='announcements', verbose_name='Автор')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    def __str__(self):
        return f'{self.title} ({self.get_category_display()})'

    class Meta:
        verbose_name = 'Объявление'
        verbose_name_plural = 'Объявления'
        ordering = ['-created_at']


class Response(models.Model):
    """Отклик на объявление"""
    text = models.TextField(verbose_name='Текст отклика')
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, related_name='responses', verbose_name='Объявление')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='responses', verbose_name='Автор отклика')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата отклика')
    is_accepted = models.BooleanField(default=False, verbose_name='Принят') # для фильтрации и принятия

    def __str__(self):
        return f'Отклик от {self.author} на {self.announcement}'

    class Meta:
        verbose_name = 'Отклик'
        verbose_name_plural = 'Отклики'

class AnnouncementFile(models.Model):
    """Модель для файлов, прикрепленных к объявлению"""
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to='announcement_files/%Y/%m/%d/', verbose_name='Файл')
    description = models.CharField(max_length=255, blank=True, null=True, verbose_name='Описание')
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата загрузки')

    def filename(self):
        return os.path.basename(self.file.name)

    def __str__(self):
        return f'Файл к {self.announcement.title}: {self.filename()}'

    class Meta:
        verbose_name = 'Файл объявления'
        verbose_name_plural = 'Файлы объявлений'