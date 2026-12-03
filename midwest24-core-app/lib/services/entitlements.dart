import 'dart:convert';

import 'package:http/http.dart' as http;

class CoreEntitlements {
  const CoreEntitlements({
    required this.enterpriseWork,
    required this.applicationHosts,
  });

  final bool enterpriseWork;
  final Set<String> applicationHosts;
}

class EntitlementService {
  EntitlementService({
    String endpoint = const String.fromEnvironment('M24_CORE_ENTITLEMENTS_URL'),
    http.Client? client,
  }) : _endpoint = Uri.tryParse(endpoint),
       _client = client;

  final Uri? _endpoint;
  final http.Client? _client;

  Future<CoreEntitlements?> load(Future<String?> Function() accessToken) async {
    final endpoint = _endpoint;
    if (endpoint == null ||
        endpoint.scheme != 'https' ||
        !endpoint.host.endsWith('.midwest24.com') ||
        endpoint.userInfo.isNotEmpty ||
        endpoint.hasQuery ||
        endpoint.hasFragment ||
        endpoint.port != 443) {
      return null;
    }
    final client = _client ?? http.Client();
    try {
      final token = await accessToken();
      if (token == null || token.isEmpty) return null;
      final request = http.Request('GET', endpoint)
        ..followRedirects = false
        ..headers.addAll({
          'Accept': 'application/json',
          'Authorization': 'Bearer $token',
        });
      final response = await http.Response.fromStream(
        await client.send(request).timeout(const Duration(seconds: 10)),
      ).timeout(const Duration(seconds: 10));
      if (response.statusCode != 200) return null;
      final data = jsonDecode(response.body);
      if (data is! Map<String, dynamic>) return null;
      final work = data['enterpriseWork'];
      final hosts = data['applicationHosts'];
      if (work is! bool ||
          hosts is! List ||
          hosts.any((host) => host is! String)) {
        return null;
      }
      return CoreEntitlements(
        enterpriseWork: work,
        applicationHosts: Set.unmodifiable(hosts.cast<String>()),
      );
    } on Exception {
      return null;
    } finally {
      if (_client == null) client.close();
    }
  }
}
