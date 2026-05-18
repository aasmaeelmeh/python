import 'dart:ui';
import 'package:flutter/material.dart';
class GlassBox extends StatelessWidget {

  final Widget child;
  const GlassBox({super.key, required this.child});

  @override
  Widget build(BuildContext context) {

    return ClipRRect(

      borderRadius: BorderRadius.circular(20),

      child: BackdropFilter(

        filter: ImageFilter.blur(sigmaX: 15, sigmaY: 15),

        child: Container(

          padding: EdgeInsets.all(16),

          decoration: BoxDecoration(

            color: Colors.white.withOpacity(0.05),

            borderRadius: BorderRadius.circular(20),

            border: Border.all(color: Colors.white.withOpacity(0.2)),

          ),

          child: child,

        ),

      ),

    );

  }
} 