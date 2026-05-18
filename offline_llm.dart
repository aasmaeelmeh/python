import 'package:google_mediapipe_genai/google_mediapipe_genai.dart';
import 'config/app_config.dart';

class OfflineLLM {
  LlmInference? _llm;

  Future<void> init() async {
    final options = LlmInferenceOptions(
      modelPath: AppConfig.localModelPath,
      maxTokens: 160,
      temperature: 0.3,
      topK: 40,
      topP: 0.95,
    );
    _llm = await LlmInference.createFromOptions(options);
  }

  Future<String> generate(String prompt) async {
    if (_llm == null) {
      throw Exception("LLM not initialized");
    }
    try {
      final response = await _llm!.generateResponse(prompt);
      return response.trim();
    } catch (_) {
      return "غير قادر على الرد حالياً";
    }
  }
}