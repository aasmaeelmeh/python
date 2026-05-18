from __future__ import annotations
from django.conf import settings
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import TranslationHistory
from .serializers import TranslationHistorySerializer

class PredictView(APIView):
    def post(self, request):
        secret = request.headers.get("X-Internal-Secret", "")
        if not secret or secret != settings.INTERNAL_API_SECRET:
            return Response({"error": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)

        text = str(request.data.get("text", "")).strip()
        translated_text = str(request.data.get("translated_text", "")).strip()
        source_lang = str(request.data.get("source_lang", "sign")).strip() or "sign"
        target_lang = str(request.data.get("target_lang", "ar")).strip() or "ar"
        confidence = float(request.data.get("confidence", 0.0) or 0.0)
        mode = str(request.data.get("mode", "WORD")).strip() or "WORD"

        if not text:
            return Response({"error": "text is required"}, status=status.HTTP_400_BAD_REQUEST)

        if not translated_text:
            translated_text = text

        obj = TranslationHistory.objects.create(
            text=text,
            translated_text=translated_text,
            source_lang=source_lang,
            target_lang=target_lang,
            confidence=confidence,
            mode=mode,
        )
        serializer = TranslationHistorySerializer(obj)
        return Response(serializer.data, status=status.HTTP_200_OK)

class TranslationHistoryViewSet(viewsets.ModelViewSet):
    queryset = TranslationHistory.objects.all()
    serializer_class = TranslationHistorySerializer