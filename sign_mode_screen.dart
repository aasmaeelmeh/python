import 'dart:async';
import 'dart:math';
import 'dart:isolate';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:camera/camera.dart';
import 'package:tflite_flutter/tflite_flutter.dart';
import 'package:google_mlkit_hand_detection/google_mlkit_hand_detection.dart';
import 'package:flutter/services.dart';
import '../services/stream_processor.dart';
import '../services/permission_service.dart';

class SignModeScreenFinal extends StatefulWidget {
  @override
  _SignModeScreenFinalState createState() => _SignModeScreenFinalState();
}

class _SignModeScreenFinalState extends State<SignModeScreenFinal> {
  CameraController? _camera;
  bool _isProcessing = false;
  final int _sequenceLength = 20;
  List<List<double>> _sequenceBuffer = [];
  Timer? _handAbsenceTimer;
  final HandDetector _handDetector = HandDetector(options: HandDetectorOptions(maxNumHands: 2, minHandConfidence: 0.7));
  Isolate? _isolate;
  SendPort? _sendPort;
  late StreamProcessor _streamProcessor;

  @override
  void initState() {
    super.initState();
    _initEverything();
  }

  Future<void> _initEverything() async {
    if (!await PermissionService.requestPermissions()) return;
    _streamProcessor = StreamProcessor();
    _streamProcessor.onLoadingChange = (val) => setState(() => _isProcessing = val);
    final cameras = await availableCameras();
    _camera = CameraController(cameras[0], ResolutionPreset.high);
    await _camera!.initialize();
    
    final receivePort = ReceivePort();
    _isolate = await Isolate.spawn(_isolateEntryPoint, receivePort.sendPort);
    _sendPort = await receivePort.first as SendPort;
    
    receivePort.listen((msg) {
      if (msg is Map) {
        _streamProcessor.onNewWord(msg['word'], msg['conf']);
      }
    });

    final jsonStr = await rootBundle.loadString('assets/labels.json');
    _sendPort!.send({'init': true, 'labels': json.decode(jsonStr)});
    _camera!.startImageStream(_processCameraFrame);
    if (mounted) setState(() {});
  }

  static void _isolateEntryPoint(SendPort mainSendPort) async {
    final receivePort = ReceivePort();
    mainSendPort.send(receivePort.sendPort);
    Interpreter interpreter = await Interpreter.fromAsset('assets/tflite_model/sign_model.tflite');
    List<String> labels = [];
    receivePort.listen((msg) {
      if (msg is Map) {
        if (msg.containsKey('init')) labels = List<String>.from(msg['labels']);
        else if (msg.containsKey('seq')) {
          var output = List.filled(1 * labels.length, 0.0).reshape([1, labels.length]);
          interpreter.run([msg['seq']], output);
          var pred = output[0];
          int maxIdx = pred.indexOf(pred.reduce(max));
          mainSendPort.send({'word': labels[maxIdx], 'conf': pred[maxIdx]});
        }
      }
    });
  }

  List<double> _normalizeLandmarksScaleInvariant(List<Hand> hands) {
    List<double> features = [];
    for (int i = 0; i < 2; i++) {
      if (i < hands.length) {
        final lm = hands[i].landmarks.values.toList();
        final x = lm.map((e) => e.x).toList();
        final y = lm.map((e) => e.y).toList();
        final minX = x.reduce(min), maxX = x.reduce(max);
        final minY = y.reduce(min), maxY = y.reduce(max);
        for (int j = 0; j < 21; j++) {
          features.add(((x[j] - minX) / (maxX - minX + 1e-6)).clamp(0.0, 1.0));
          features.add(((y[j] - minY) / (maxY - minY + 1e-6)).clamp(0.0, 1.0));
        }
      } else {
        features.addAll(List.filled(42, 0.0));
      }
    }
    return features;
  }

  void _processCameraFrame(CameraImage image) {
    final hands = _handDetector.processImage(InputImage.fromBytes(bytes: image.planes[0].bytes, inputImageData: InputImageData(size: Size(image.width.toDouble(), image.height.toDouble()), imageRotation: InputImageRotation.rotation0deg, inputImageFormat: InputImageFormat.nv21, planeData: [])));
    if (hands.isEmpty) {
      _handAbsenceTimer ??= Timer(const Duration(milliseconds: 2500), () {
        _sequenceBuffer.clear();
        _streamProcessor.clearBuffer();
      });
    } else {
      _handAbsenceTimer?.cancel();
      _handAbsenceTimer = null;
      _sequenceBuffer.add(_normalizeLandmarksScaleInvariant(hands));
      if (_sequenceBuffer.length >= _sequenceLength) {
        _sendPort?.send({'seq': List.from(_sequenceBuffer)});
        _sequenceBuffer.clear();
      }
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(body: _camera?.value.isInitialized ?? false ? CameraPreview(_camera!) : const Center(child: CircularProgressIndicator()));

  @override
  void dispose() {
    _handAbsenceTimer?.cancel();
    _camera?.dispose();
    _isolate?.kill();
    super.dispose();
  }
}