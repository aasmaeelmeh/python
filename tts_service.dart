import 'package:flutter_tts/flutter_tts.dart';
import 'ai_service.dart';

class TTSService {
  final FlutterTts _tts = FlutterTts();
  final AIService _ai = AIService();

  TTSService() {
    _initTTS();
  }

  Future<void> _initTTS() async {
    await _tts.setLanguage("ar-SA"); 
    await _tts.setSpeechRate(0.9);
    await _tts.setVolume(1.0);
    await _tts.setPitch(1.0);

    await _tts.setEngine("com.google.android.tts"); 
  }

  Future<void> speakArabic(String text) async {
    try {
      print("🔊 Speaking: $text");
      await _tts.speak(text);
    } catch (e) {
      print("❌ TTS Error: $e");
    }
  }

  Future<void> speakFrench(String text) async {
    await _tts.setLanguage("fr-FR");
    await _tts.speak(text);
  }

  Future<void> stop() async {
    await _tts.stop();
  }

  Future<bool> isSpeaking() async {
    return await _tts.isSpeaking ?? false;
  }
}