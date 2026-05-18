import 'package:tflite_flutter/tflite_flutter.dart';

class ModelLoader {
  static Future<Interpreter> loadModel(String path) async {
    return await Interpreter.fromAsset(path);
  }
}