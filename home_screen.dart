import 'package:flutter/material.dart';
import 'sign_mode_screen.dart';
import 'text_mode_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Image.asset("assets/logo.png", width: 200),
            const SizedBox(height: 20),
            const Text("MoroSign AI", style: TextStyle(fontSize: 40)),
            const SizedBox(height: 10),
            ElevatedButton(
              onPressed: () {
                Navigator.push(context, MaterialPageRoute(builder: (_) => SignModeScreen()));
              },
              child: const Text("Sign Mode"),
            ),
            ElevatedButton(
              onPressed: () {
                Navigator.push(context, MaterialPageRoute(builder: (_) => TextModeScreen()));
              },
              child: const Text("Text Mode"),
            ),
          ],
        ),
      ),
    );
  }
}