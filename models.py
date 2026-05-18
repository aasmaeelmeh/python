from django.db import models

class TranslationHistory(models.Model):
    text = models.TextField()
    translated_text = models.TextField(blank=True, default="")
    source_lang = models.CharField(max_length=32, default="sign")
    target_lang = models.CharField(max_length=32, default="ar")
    confidence = models.FloatField(default=0.0)
    mode = models.CharField(max_length=32, default="WORD")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["created_at"]),
            models.Index(fields=["source_lang", "target_lang"]),
        ]

    def __str__(self):
        return f"{self.text[:24]} -> {self.translated_text[:24]}"