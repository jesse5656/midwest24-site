import 'package:flutter_appauth/flutter_appauth.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:local_auth/local_auth.dart';

/// Public OIDC client for the mobile launcher. No client secret belongs here.
class AuthService {
  static const issuer =
      'https://auth.midwest24.com/application/o/midwest24-core-mobile/';
  static const clientId = 'UZuniXqhEm1PlFXweDivbTvjZ9sx5icmVRjGhB6F';
  static const redirectUrl = 'com.midwest24.core:/oauth2redirect';
  static const _accessKey = 'core_access_token';
  static const _refreshKey = 'core_refresh_token';
  static const _expiryKey = 'core_access_expiry';
  static const _biometricKey = 'core_biometric_unlock';

  final FlutterAppAuth _appAuth;
  final FlutterSecureStorage _storage;
  final LocalAuthentication _localAuth;

  AuthService({
    FlutterAppAuth? appAuth,
    FlutterSecureStorage? storage,
    LocalAuthentication? localAuth,
  }) : _appAuth = appAuth ?? const FlutterAppAuth(),
       _storage = storage ?? const FlutterSecureStorage(),
       _localAuth = localAuth ?? LocalAuthentication();

  Future<bool> biometricEnabled() async =>
      (await _storage.read(key: _biometricKey)) == 'true';

  Future<bool> biometricAvailable() async {
    try {
      return await _localAuth.canCheckBiometrics &&
          await _localAuth.isDeviceSupported();
    } catch (_) {
      return false;
    }
  }

  Future<bool> setBiometricEnabled(bool enabled) async {
    if (enabled) {
      if (!await biometricAvailable()) return false;
      final authenticated = await _localAuth.authenticate(
        localizedReason:
            'Confirm your identity to enable Midwest24 Core biometric unlock.',
        options: const AuthenticationOptions(
          biometricOnly: true,
          stickyAuth: true,
        ),
      );
      if (!authenticated) return false;
    }
    await _storage.write(key: _biometricKey, value: enabled.toString());
    return true;
  }

  Future<String?> accessToken() async {
    final token = await _storage.read(key: _accessKey);
    if (token == null) return _refresh();
    final expiry = DateTime.tryParse(
      await _storage.read(key: _expiryKey) ?? '',
    );
    if (expiry != null &&
        DateTime.now().toUtc().isBefore(
          expiry.subtract(const Duration(minutes: 1)),
        )) {
      return token;
    }
    return _refresh();
  }

  Future<String?> restoreSession({required bool requireBiometrics}) async {
    final hasSession =
        await _storage.read(key: _accessKey) != null ||
        await _storage.read(key: _refreshKey) != null;
    if (!hasSession) return null;
    if (requireBiometrics &&
        !await _localAuth.authenticate(
          localizedReason: 'Unlock Midwest24 Core.',
          options: const AuthenticationOptions(
            biometricOnly: true,
            stickyAuth: true,
          ),
        ))
      return null;
    return accessToken();
  }

  Future<void> signIn() async {
    if (clientId.startsWith('REPLACE_')) {
      throw StateError('The Authentik public client ID is not configured.');
    }
    final response = await _appAuth.authorizeAndExchangeCode(
      AuthorizationTokenRequest(
        clientId,
        redirectUrl,
        issuer: issuer,
        scopes: const ['openid', 'profile', 'email', 'offline_access'],
      ),
    );
    if (response.accessToken == null) {
      throw StateError('Authentik did not return an access token.');
    }
    await _save(response);
  }

  Future<void> signOut() async {
    await _storage.deleteAll();
  }

  Future<String?> _refresh() async {
    final refresh = await _storage.read(key: _refreshKey);
    if (refresh == null || clientId.startsWith('REPLACE_')) return null;
    try {
      final response = await _appAuth.token(
        TokenRequest(
          clientId,
          redirectUrl,
          issuer: issuer,
          refreshToken: refresh,
          scopes: const ['openid', 'profile', 'email', 'offline_access'],
        ),
      );
      if (response.accessToken == null) return null;
      await _save(response);
      return response.accessToken;
    } catch (_) {
      await signOut();
      return null;
    }
  }

  Future<void> _save(TokenResponse response) async {
    await _storage.write(key: _accessKey, value: response.accessToken);
    if (response.refreshToken != null) {
      await _storage.write(key: _refreshKey, value: response.refreshToken);
    }
    await _storage.write(
      key: _expiryKey,
      value: response.accessTokenExpirationDateTime?.toUtc().toIso8601String(),
    );
  }
}
