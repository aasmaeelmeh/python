from django.contrib import admin
from .models import TranslationHistory

@admin.register(TranslationHistory)
class TranslationHistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "text", "translated_text", "source_lang", "target_lang", "confidence", "mode", "created_at")
    search_fields = ("text", "translated_text", "source_lang", "target_lang")
    list_filter = ("source_lang", "target_lang", "mode", "created_at")