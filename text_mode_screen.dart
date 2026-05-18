import 'package:flutter/material.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:translator/translator.dart';

class TextModeScreen extends StatefulWidget {
  @override
  _TextModeScreenState createState() => _TextModeScreenState();
}

class _TextModeScreenState extends State<TextModeScreen> {
  final controller = TextEditingController();
  final FlutterTts tts = FlutterTts();
  final translator = GoogleTranslator();

  bool isSpeaking = false;

  // اللغات المتاحة
  final Map<String, String> langs = {
    "العربية": "ar",
    "الفرنسية": "fr",
    "الإنجليزية": "en",
    "الإسبانية": "es",
  };

  List<String> selectedLangs = ["ar", "fr", "en", "es"];

  @override
  void initState() {
    super.initState();
    tts.awaitSpeakCompletion(true);
  }

  Future<void> speakSequential(String text) async {
    if (isSpeaking || text.trim().isEmpty) return;

    setState(() => isSpeaking = true);

    try {
      Map<String, String> translations = {"ar": text};

      // 🔥 ترجمة حسب الاختيار
      for (var lang in selectedLangs) {
        if (lang == "ar") continue;
        try {
          final t = await translator.translate(text, to: lang);
          translations[lang] = t.text;
        } catch (_) {
          translations[lang] = text; // fallback
        }
      }

      // 🔥 نطق متتابع
      for (var lang in selectedLangs) {
        await tts.setLanguage(lang);
        await tts.speak(translations[lang]!);
      }

    } catch (e) {
      print("❌ Error: $e");
    }

    setState(() => isSpeaking = false);
  }

  Widget buildLangSelector() {
    return Wrap(
      spacing: 10,
      children: langs.entries.map((entry) {
        return FilterChip(
          label: Text(entry.key),
          selected: selectedLangs.contains(entry.value),
          onSelected: (val) {
            setState(() {
              val
                  ? selectedLangs.add(entry.value)
                  : selectedLangs.remove(entry.value);
            });
          },
        );
      }).toList(),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Text Mode")),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          children: [
            TextField(controller: controller),
            const SizedBox(height: 20),

            buildLangSelector(),

            const SizedBox(height: 20),

            ElevatedButton(
              onPressed: () => speakSequential(controller.text),
              child: const Text("🔊 Speak"),
            ),
          ],
        ),
      ),
    );
  }
}