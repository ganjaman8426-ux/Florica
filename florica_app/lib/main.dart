import 'package:flutter/material.dart';

import 'screens/auth_screen.dart';
import 'theme.dart';

void main() {
  runApp(const FloricaApp());
}

class FloricaApp extends StatelessWidget {
  const FloricaApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'FLORiCa',
      debugShowCheckedModeBanner: false,
      theme: floricaTheme,
      home: const AuthScreen(),
    );
  }
}
