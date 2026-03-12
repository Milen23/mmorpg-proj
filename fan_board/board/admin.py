from django.contrib import admin
from .models import Announcement, Response

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'created_at')
    list_filter = ('category', 'created_at')
    search_fields = ('title', 'content')

@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ('announcement', 'author', 'created_at', 'is_accepted')
    list_filter = ('is_accepted', 'created_at')