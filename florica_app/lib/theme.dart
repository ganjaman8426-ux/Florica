import 'package:flutter/material.dart';

// Палитра FlORiCa HoReCa (Minimalist Luxury) — из uiux_designer.
const Color ivory = Color(0xFFF6F1E7);
const Color sage = Color(0xFF8A9B7C);
const Color charcoal = Color(0xFF33332E);
const Color gold = Color(0xFFBFA76A);
const Color sageLight = Color(0xFFE2E8D8);

final ThemeData floricaTheme = ThemeData(
  useMaterial3: true,
  primaryColor: sage,
  scaffoldBackgroundColor: ivory,
  colorScheme: const ColorScheme.light(
    primary: sage,
    secondary: gold,
    surface: ivory,
    onSurface: charcoal,
  ),
  appBarTheme: const AppBarTheme(
    backgroundColor: ivory,
    foregroundColor: charcoal,
    elevation: 0,
  ),
  elevatedButtonTheme: ElevatedButtonThemeData(
    style: ElevatedButton.styleFrom(
      backgroundColor: sage,
      foregroundColor: ivory,
    ),
  ),
  cardTheme: const CardThemeData(color: Colors.white),
);
