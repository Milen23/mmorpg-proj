from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import FileResponse, Http404
import os
from .models import Announcement, Response, AnnouncementFile  # Добавлен AnnouncementFile
from .forms import AnnouncementForm, ResponseForm, AnnouncementFileForm  # Добавлен AnnouncementFileForm
from .utils import send_response_notification
from django.conf import settings

@login_required
def download_file(request, pk):
    """Скачивание прикрепленного файла"""
    try:
        file_obj = AnnouncementFile.objects.get(pk=pk)
        # Проверяем, что пользователь имеет доступ (любой авторизованный)
        if request.user.is_authenticated:
            file_path = file_obj.file.path
            if os.path.exists(file_path):
                response = FileResponse(open(file_path, 'rb'))
                response['Content-Disposition'] = f'attachment; filename="{file_obj.filename()}"'
                return response
            else:
                messages.error(request, 'Файл не найден на сервере')
                return redirect('announcement_detail', pk=file_obj.announcement.pk)
        else:
            messages.error(request, 'Необходимо авторизоваться для скачивания файлов')
            return redirect('login')
    except AnnouncementFile.DoesNotExist:
        raise Http404("Файл не найден")

class AnnouncementListView(ListView):
    """Список всех объявлений"""
    model = Announcement
    template_name = 'board/announcement_list.html'
    context_object_name = 'announcements'
    paginate_by = 10

    def get_queryset(self):
        # Можно добавить фильтрацию по категории через GET параметр
        queryset = super().get_queryset()
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category=category)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Передаем список категорий для фильтрации
        context['categories'] = Announcement._meta.get_field('category').choices
        context['current_category'] = self.request.GET.get('category', '')
        return context


class AnnouncementDetailView(DetailView):
    """Детальная страница объявления"""
    model = Announcement
    template_name = 'board/announcement_detail.html'
    context_object_name = 'announcement'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['response_form'] = ResponseForm()
        return context

    def post(self, request, *args, **kwargs):
        """Обработка отклика на объявление"""
        self.object = self.get_object()
        form = ResponseForm(request.POST)

        if form.is_valid():
            response = form.save(commit=False)
            response.announcement = self.object
            response.author = request.user
            response.save()

            print(f"\n=== Отклик сохранен, отправляем уведомление ===")
            print(f"ID отклика: {response.pk}")
            print(f"Автор объявления: {self.object.author.email}")
            print(f"Настройки email:")
            print(f"  BACKEND: {settings.EMAIL_BACKEND}")
            print(f"  FROM: {settings.DEFAULT_FROM_EMAIL}")
            print(f"  SITE_URL: {settings.SITE_URL}")

            # Отправляем уведомление автору объявления
            success = send_response_notification(response)

            if success:
                messages.success(request, 'Ваш отклик успешно отправлен! Автор получил уведомление.')
            else:
                messages.warning(request,
                                 'Ваш отклик отправлен, но не удалось доставить уведомление автору. Возможно, проблемы с почтовым сервером.')

            return redirect('announcement_detail', pk=self.object.pk)

        # Если форма невалидна, показываем страницу с ошибками
        context = self.get_context_data(object=self.object)
        context['response_form'] = form
        return self.render_to_response(context)


from .models import Announcement, Response, AnnouncementFile
from .forms import AnnouncementForm, ResponseForm, AnnouncementFileForm


class AnnouncementCreateView(LoginRequiredMixin, CreateView):
    """Создание нового объявления"""
    model = Announcement
    form_class = AnnouncementForm
    template_name = 'board/announcement_form.html'
    success_url = reverse_lazy('announcement_list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)

        # Обработка загруженных файлов
        files = self.request.FILES.getlist('files')
        descriptions = self.request.POST.getlist('file_descriptions')

        for i, file in enumerate(files):
            description = descriptions[i] if i < len(descriptions) else ''
            if file:  # Проверяем, что файл действительно есть
                AnnouncementFile.objects.create(
                    announcement=self.object,
                    file=file,
                    description=description
                )

        messages.success(self.request, 'Объявление успешно создано!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['file_form'] = AnnouncementFileForm()
        return context


class AnnouncementUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Редактирование объявления"""
    model = Announcement
    form_class = AnnouncementForm
    template_name = 'board/announcement_form.html'

    def test_func(self):
        announcement = self.get_object()
        return self.request.user == announcement.author

    def handle_no_permission(self):
        messages.error(self.request, 'У вас нет прав для редактирования этого объявления')
        return redirect('announcement_detail', pk=self.get_object().pk)

    def form_valid(self, form):
        response = super().form_valid(form)

        # Обработка новых файлов
        files = self.request.FILES.getlist('files')
        descriptions = self.request.POST.getlist('file_descriptions')

        for i, file in enumerate(files):
            description = descriptions[i] if i < len(descriptions) else ''
            if file:
                AnnouncementFile.objects.create(
                    announcement=self.object,
                    file=file,
                    description=description
                )

        messages.success(self.request, 'Объявление успешно обновлено!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['file_form'] = AnnouncementFileForm()
        return context

    def get_success_url(self):
        return reverse_lazy('announcement_detail', kwargs={'pk': self.object.pk})

class AnnouncementDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Удаление объявления"""
    model = Announcement
    template_name = 'board/announcement_confirm_delete.html'
    success_url = reverse_lazy('announcement_list')

    def test_func(self):
        """Проверка, является ли текущий пользователь автором объявления"""
        announcement = self.get_object()
        return self.request.user == announcement.author

    def handle_no_permission(self):
        messages.error(self.request, 'У вас нет прав для удаления этого объявления')
        return redirect('announcement_detail', pk=self.get_object().pk)

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Объявление успешно удалено!')
        return super().delete(request, *args, **kwargs)


class MyResponsesView(LoginRequiredMixin, ListView):
    """Приватная страница с откликами на объявления пользователя"""
    model = Response
    template_name = 'board/my_responses.html'
    context_object_name = 'responses'
    paginate_by = 20

    def get_queryset(self):
        """Получаем все отклики на объявления текущего пользователя"""
        queryset = Response.objects.filter(
            announcement__author=self.request.user
        ).select_related('announcement', 'author')

        # Фильтрация по объявлению
        announcement_id = self.request.GET.get('announcement')
        if announcement_id:
            queryset = queryset.filter(announcement_id=announcement_id)

        # Сортировка - сначала новые
        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Получаем все объявления текущего пользователя для фильтра
        context['user_announcements'] = Announcement.objects.filter(
            author=self.request.user
        )
        context['current_announcement'] = self.request.GET.get('announcement', '')
        return context


@login_required
def accept_response(request, pk):
    """Принятие отклика"""
    response = get_object_or_404(Response, pk=pk)

    # Проверяем, что текущий пользователь - автор объявления
    if request.user == response.announcement.author:
        response.is_accepted = True
        response.save()
        messages.success(request, f'Отклик от {response.author.username} принят!')
        # Здесь позже добавим отправку email
    else:
        messages.error(request, 'У вас нет прав для принятия этого отклика')

    return redirect('my_responses')


@login_required
def delete_response(request, pk):
    """Удаление отклика"""
    response = get_object_or_404(Response, pk=pk)

    # Проверяем, что текущий пользователь - автор объявления
    if request.user == response.announcement.author:
        response.delete()
        messages.success(request, 'Отклик удален')
    else:
        messages.error(request, 'У вас нет прав для удаления этого отклика')

    return redirect('my_responses')