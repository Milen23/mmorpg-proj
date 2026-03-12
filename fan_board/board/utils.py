from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import logging

logger = logging.getLogger(__name__)


def send_response_notification(response):
    """
    Отправка уведомления автору объявления о новом отклике
    """
    try:
        announcement = response.announcement
        author = announcement.author

        print(f"\n=== Отправка уведомления о новом отклике ===")
        print(f"Кому: {author.email}")
        print(f"От: {settings.DEFAULT_FROM_EMAIL}")
        print(f"Тема: Новый отклик на ваше объявление: {announcement.title}")

        # Тема письма
        subject = f'Новый отклик на ваше объявление: {announcement.title}'

        # Контекст для шаблона
        context = {
            'author_name': author.username,
            'announcement_title': announcement.title,
            'announcement_url': f'{settings.SITE_URL}{reverse("announcement_detail", args=[announcement.pk])}',
            'response_author': response.author.username,
            'response_text': response.text,
            'responses_url': f'{settings.SITE_URL}{reverse("my_responses")}',
        }

        print(f"Контекст подготовлен")

        # Рендерим HTML-шаблон письма
        html_message = render_to_string('emails/response_notification.html', context)
        plain_message = strip_tags(html_message)

        print(f"Шаблон отрендерен, длина HTML: {len(html_message)} символов")

        # Отправляем письмо
        result = send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[author.email],
            html_message=html_message,
            fail_silently=False,  # Важно! Не игнорировать ошибки
        )

        print(f"Результат отправки: {result} (1 - успешно, 0 - ошибка)")
        print("=== Письмо отправлено успешно ===\n")
        return True

    except Exception as e:
        print(f"\n!!! ОШИБКА отправки письма: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        print("!!!\n")
        return False


