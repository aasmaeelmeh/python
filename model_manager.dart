import 'dart:io';
import 'package:path_provider/path_provider.dart';
import 'package:dio/dio.dart';

class ModelManager {
  Future<String> getModelPath() async {
    final dir = await getApplicationDocumentsDirectory();
    return "${dir.path}/gemma.bin";
  }

  Future<bool> isModelDownloaded() async {
    final path = await getModelPath();
    return File(path).existsSync();
  }

  Future downloadModel() async {
    final path = await getModelPath();

    await Dio().download(
      "https://your-server.com/gemma.bin",
      path,
    );
  }
}