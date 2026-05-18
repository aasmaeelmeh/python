import 'dart:convert';
import 'package:http/http.dart' as http;
import '../config/app_config.dart';
import '../offline_llm.dart';

class AIService {
  final OfflineLLM _offlineLLM = OfflineLLM();
  bool _initialized = false;

  Future<void> _ensureInit() async {
    if (!_initialized) {
      await _offlineLLM.init();
      _initialized = true;
    }
  }

  Future<String> refineText(List<String> words) async {
    final joined = words.join(' ').trim();

    try {
      final response = await http
          .post(
            Uri.parse("${AppConfig.backendUrl}/predict/"),
            headers: {
              "Content-Type": "application/json",
              "X-Internal-Secret": AppConfig.internalApiSecret,
            },
            body: jsonEncode({
              "text": joined,
              "translated_text": joined,
              "source_lang": "sign",
              "target_lang": "ar",
              "mode": "WORD",
              "confidence": 0.0,
            }),
          )
          .timeout(const Duration(seconds: 5));

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data is Map && data['translated_text'] != null) {
          return data['translated_text'].toString();
        }
      }
    } catch (_) {}

    await _ensureInit();
    return await _offlineLLM.generate(joined);
  }
}