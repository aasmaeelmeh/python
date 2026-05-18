import 'package:flutter/material.dart';
import 'config/app_config.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const VoxSignMobileApp());
}

class VoxSignMobileApp extends StatelessWidget {
  const VoxSignMobileApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'VoxSign AI',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(useMaterial3: true),
      home: const HomeScreen(),
    );
  }
}

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('VoxSign AI')),
      body: Center(
        child: Text(
          'Sequence: ${AppConfig.sequenceLength}, Features: ${AppConfig.features}',
        ),
      ),
    );
  }
}