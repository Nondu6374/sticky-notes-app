from django.contrib import admin

from .models import Note


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'colour', 'created_at', 'updated_at')
    list_filter = ('colour',)
    search_fields = ('title', 'content')
