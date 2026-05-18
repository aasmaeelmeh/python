import 'dart:convert';
import 'package:http/http.dart' as http;
import '../config/app_config.dart';
import '../services/tts_service.dart';

class StreamProcessor {
  final TTSService _tts = TTSService();
  final List<String> _wordBuffer = [];
  
  static const int BUFFER_TRIGGER = 4;
  bool isProcessing = false;
  Function(bool)? onLoadingChange;

  Future<void> onNewWord(String word, double confidence) async {
    if (confidence < 0.75 || isProcessing) return;
    _wordBuffer.add(word);
    if (_wordBuffer.length >= BUFFER_TRIGGER) await _processBuffer();
  }

  Future<void> _processBuffer() async {
    if (_wordBuffer.isEmpty) return;
    isProcessing = true;
    onLoadingChange?.call(true);
    
    try {
      final response = await http.post(
        Uri.parse('${AppConfig.baseUrl}/predict/'),
        headers: {
          'Content-Type': 'application/json',
          'X-Internal-Secret': AppConfig.internalApiSecret,
        },
        body: jsonEncode({'words': _wordBuffer}),
      ).timeout(Duration(seconds: 5));

      if (response.statusCode == 200) {
        final refined = jsonDecode(response.body)['refined'];
        await _tts.speakArabic(refined);
      } else {
        throw Exception('Server returned ${response.statusCode}');
      }
    } catch (e) {
      print("⚠️ API failed, falling back to Local Mode: $e");
      await _tts.speakArabic(_wordBuffer.join(' '));
    } finally {
      _wordBuffer.clear();
      isProcessing = false;
      onLoadingChange?.call(false);
    }
  }

  void clearBuffer() => _wordBuffer.clear();
  Future<void> forceProcess() => _processBuffer();
}