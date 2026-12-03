import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:midwest24_core_mobile/services/entitlements.dart';
import 'package:midwest24_core_mobile/main.dart';
import 'package:midwest24_core_mobile/services/auth_service.dart';

void main() {
  testWidgets('Core welcome screen presents Authentik sign-in', (tester) async {
    await tester.pumpWidget(CoreAppShell(auth: _SignedInAuth()));
    await tester.pumpAndSettle();
    expect(find.text('Midwest24 Core'), findsOneWidget);
    expect(find.text('Sign in with Midwest24 Identity'), findsOneWidget);
  });

  testWidgets(
    'sign-in without verified grants shows only the browser fallback',
    (tester) async {
      await tester.pumpWidget(CoreAppShell(auth: _SignedInAuth()));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Sign in with Midwest24 Identity'));
      await tester.pumpAndSettle();

      expect(find.text('Application access unavailable'), findsOneWidget);
      expect(find.text('Open Enterprise in browser'), findsOneWidget);
      expect(find.text('Vault'), findsNothing);
      expect(find.text('Midwest24 Core Admin'), findsNothing);
      expect(find.text('Search applications'), findsNothing);
    },
  );
  testWidgets('employee work appears only after the server confirms access', (
    tester,
  ) async {
    final service = EntitlementService(
      endpoint: 'https://gateway.midwest24.com/core/entitlements',
      client: MockClient((request) async {
        expect(request.followRedirects, isFalse);
        expect(request.headers['authorization'], 'Bearer fixture-token');
        return http.Response(
          '{"enterpriseWork":true,"applicationHosts":["manual.midwest24.com"]}',
          200,
        );
      }),
    );
    await tester.pumpWidget(
      CoreAppShell(auth: _SignedInAuth(), entitlements: service),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.text('Sign in with Midwest24 Identity'));
    await tester.pumpAndSettle();

    expect(find.text('Enterprise Work'), findsOneWidget);
    expect(find.text('Open Enterprise Work in browser'), findsOneWidget);
    expect(find.text('Manual'), findsOneWidget);
    expect(find.text('Vault'), findsNothing);
  });

  test('an untrusted endpoint never receives the session token', () async {
    final service = EntitlementService(
      endpoint: 'https://gateway.midwest24.com.example.test/core/entitlements',
    );
    final result = await service.load(
      () async => throw StateError('Token was read'),
    );
    expect(result, isNull);
  });
  testWidgets(
    'restored Work is rechecked and hidden when resume unlock fails',
    (tester) async {
      final auth = _SignedInAuth(
        restoredToken: 'fixture-token',
        biometrics: true,
      );
      var lookups = 0;
      final service = EntitlementService(
        endpoint: 'https://gateway.midwest24.com/core/entitlements',
        client: MockClient((_) async {
          lookups++;
          return http.Response(
            '{"enterpriseWork":true,"applicationHosts":[]}',
            200,
          );
        }),
      );
      await tester.pumpWidget(CoreAppShell(auth: auth, entitlements: service));
      await tester.pumpAndSettle();
      expect(find.text('Enterprise Work'), findsOneWidget);
      expect(auth.biometricChecks, [true]);
      expect(lookups, 1);

      auth.restoredToken = null;
      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.paused);
      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.resumed);
      await tester.pumpAndSettle();

      expect(auth.biometricChecks, [true, true]);
      expect(lookups, 1);
      expect(find.text('Enterprise Work'), findsNothing);
      expect(find.text('Sign in with Midwest24 Identity'), findsOneWidget);

      await tester.tap(find.text('Sign in with Midwest24 Identity'));
      await tester.pumpAndSettle();
      expect(auth.biometricChecks, [true, true, true]);
      expect(lookups, 1);
      expect(find.text('Enterprise Work'), findsNothing);
    },
  );
}

class _SignedInAuth extends AuthService {
  _SignedInAuth({this.restoredToken, this.biometrics = false});

  String? restoredToken;
  final bool biometrics;
  final biometricChecks = <bool>[];

  @override
  Future<bool> biometricEnabled() async => biometrics;

  @override
  Future<String?> restoreSession({required bool requireBiometrics}) async {
    biometricChecks.add(requireBiometrics);
    return restoredToken;
  }

  @override
  Future<void> signIn() async {}

  @override
  Future<String?> accessToken() async => 'fixture-token';
}
