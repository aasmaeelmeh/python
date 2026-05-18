from rest_framework import serializers
from .models import TranslationHistory

class TranslationHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TranslationHistory
        fields = [
            "id",
            "text",
            "translated_text",
            "source_lang",
            "target_lang",
            "confidence",
            "mode",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]