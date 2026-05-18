class AppConfig {
  static const int sequenceLength = 20;
  static const int features = 84;

  static const String geminiApiKey =
      String.fromEnvironment('GEMINI_API_KEY', defaultValue: '');
  static const String backendUrl =
      String.fromEnvironment('FLUTTER_BACKEND_URL', defaultValue: 'http://127.0.0.1:8000/api');
  static const String internalApiSecret =
      String.fromEnvironment('INTERNAL_API_SECRET', defaultValue: 'PRO_SCIENCE_COMP_2026');
  static const String localModelPath =
      String.fromEnvironment('FLUTTER_LOCAL_MODEL_PATH', defaultValue: 'assets/models/gemma-2b-it-gpu.tflite');
}