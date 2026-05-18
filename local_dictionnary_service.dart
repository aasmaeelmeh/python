import 'package:shared_preferences/shared_preferences.dart';

class LocalDictionaryService {
  static const String KEY = "user_words";

  Future<void> saveWord(String word) async {
    final prefs = await SharedPreferences.getInstance();
    final words = prefs.getStringList(KEY) ?? [];

    if (!words.contains(word)) {
      words.add(word);
      await prefs.setStringList(KEY, words);
    }
  }

  Future<List<String>> getWords() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getStringList(KEY) ?? [];
  }
}