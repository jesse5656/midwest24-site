import 'package:flutter/material.dart';

abstract final class CoreTheme {
  static const navy = Color(0xFF001F4D);
  static const blue = Color(0xFF0EA5FF);
  static const brightBlue = Color(0xFF22B8FF);
  static const ink = Color(0xFF10233F);

  static ThemeData light() => _base(Brightness.light, const Color(0xFFF4F7FB), Colors.white, ink, navy);
  static ThemeData dark() => _base(Brightness.dark, const Color(0xFF061225), const Color(0xFF09172D), const Color(0xFFE8F1FC), const Color(0xFF8ED3FF));

  static ThemeData _base(Brightness brightness, Color background, Color surface, Color text, Color primary) {
    final scheme = ColorScheme.fromSeed(seedColor: blue, brightness: brightness).copyWith(
      primary: primary,
      onPrimary: brightness == Brightness.light ? Colors.white : navy,
      secondary: brightBlue,
      surface: surface,
      onSurface: text,
      surfaceContainerHighest: brightness == Brightness.light ? const Color(0xFFE8EFF7) : const Color(0xFF152947),
      outline: brightness == Brightness.light ? const Color(0xFFB8C7D8) : const Color(0xFF8193AA),
    );
    final type = Typography.material2021().black.apply(bodyColor: text, displayColor: text);
    return ThemeData(
      useMaterial3: true,
      brightness: brightness,
      colorScheme: scheme,
      scaffoldBackgroundColor: background,
      textTheme: type.copyWith(headlineLarge: type.headlineLarge?.copyWith(fontWeight: FontWeight.w900, letterSpacing: -1), headlineMedium: type.headlineMedium?.copyWith(fontWeight: FontWeight.w900), titleLarge: type.titleLarge?.copyWith(fontWeight: FontWeight.w800)),
      appBarTheme: AppBarTheme(backgroundColor: background, foregroundColor: text, elevation: 0, surfaceTintColor: Colors.transparent),
      cardTheme: CardThemeData(elevation: 1, shadowColor: navy.withValues(alpha: 0.08), color: surface, surfaceTintColor: Colors.transparent, margin: EdgeInsets.zero, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24), side: BorderSide(color: scheme.outline.withValues(alpha: 0.2)))),
      inputDecorationTheme: InputDecorationTheme(filled: true, fillColor: scheme.surfaceContainerHighest.withValues(alpha: 0.45), contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14), border: OutlineInputBorder(borderRadius: BorderRadius.circular(16), borderSide: BorderSide(color: scheme.outline)), enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(16), borderSide: BorderSide(color: scheme.outline.withValues(alpha: 0.5))), focusedBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(16), borderSide: const BorderSide(color: blue, width: 2))),
      filledButtonTheme: FilledButtonThemeData(style: FilledButton.styleFrom(minimumSize: const Size(48, 52), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)), textStyle: const TextStyle(fontWeight: FontWeight.w800))),
      navigationBarTheme: NavigationBarThemeData(height: 76, backgroundColor: surface, indicatorColor: brightBlue.withValues(alpha: 0.18)),
    );
  }
}
