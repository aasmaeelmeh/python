import 'package:google_mlkit_translation/google_mlkit_translation.dart';
import 'ai_service.dart';

class TranslationService {
  final onDevice = OnDeviceTranslator(
    sourceLanguage: TranslateLanguage.english,
    targetLanguage: TranslateLanguage.arabic,
  );

  final ai = AIService();

  Future<String> translate(String text) async {
    if (await ai.isOnline()) {
      return _onlineTranslate(text);
    } else {
      return onDevice.translateText(text);
    }
  }

  Future<String> _onlineTranslate(String text) async {
    // استعمل Google Cloud API
    return text; // placeholder
  }
}