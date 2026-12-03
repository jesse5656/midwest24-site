import 'package:flutter/material.dart';
import 'core_theme.dart';
import 'services/auth_service.dart';
import 'services/catalog.dart';
import 'services/entitlements.dart';

void main() => runApp(const CoreAppShell());

class CoreAppShell extends StatefulWidget {
  const CoreAppShell({super.key, this.auth, this.entitlements});

  final AuthService? auth;
  final EntitlementService? entitlements;
  @override
  State<CoreAppShell> createState() => _CoreAppShellState();
}

class _CoreAppShellState extends State<CoreAppShell> with WidgetsBindingObserver {
  late final _auth = widget.auth ?? AuthService();
  late final _entitlementService = widget.entitlements ?? EntitlementService();
  CoreEntitlements? _grants;
  bool _signingIn = false;
  bool _restoringSession = true;
  bool _recheckOnResume = false;
  bool _signedIn = false;
  bool _biometricEnabled = false;
  int _section = 0;
  String? _error;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _restoreSession();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused && _signedIn) {
      _recheckOnResume = true;
    } else if (state == AppLifecycleState.resumed && _recheckOnResume) {
      _recheckOnResume = false;
      _restoreSession();
    }
  }

  Future<void> _restoreSession() async {
    setState(() {
      _grants = null;
      _signedIn = false;
      _restoringSession = true;
    });
    try {
      final biometric = await _auth.biometricEnabled();
      if (!mounted) return;
      setState(() => _biometricEnabled = biometric);
      final token = await _auth.restoreSession(requireBiometrics: biometric);
      if (!mounted || token == null) return;
      final grants = await _entitlementService.load(() async => token);
      if (mounted) _showSession(grants);
    } catch (_) {
      if (mounted) setState(() => _error = 'Your session could not be restored. Sign in to continue.');
    } finally {
      if (mounted) setState(() => _restoringSession = false);
    }
  }

  void _showSession(CoreEntitlements? grants) {
    setState(() {
      _grants = grants;
      _section = 0;
      _error = null;
      _signedIn = true;
    });
  }

  Future<void> _signIn() async {
    if (_signingIn) return;
    setState(() {
      _error = null;
      _signingIn = true;
    });
    try {
      await _auth.signIn();
      final token = _biometricEnabled
          ? await _auth.restoreSession(requireBiometrics: true)
          : await _auth.accessToken();
      if (token == null) {
        if (mounted) setState(() => _error = 'Unlock Midwest24 Core to continue.');
        return;
      }
      final grants = await _entitlementService.load(() async => token);
      if (mounted) _showSession(grants);
    } catch (_) {
      if (mounted) setState(() => _error = 'Sign-in could not be completed. Try again.');
    } finally {
      if (mounted) setState(() => _signingIn = false);
    }
  }

  Future<void> _setBiometrics(bool enabled) async {
    final saved = await _auth.setBiometricEnabled(enabled);
    if (!mounted) return;
    if (saved) {
      setState(() => _biometricEnabled = enabled);
    } else {
      setState(() => _error = 'Biometric unlock was not enabled. Check that a fingerprint or face is enrolled.');
    }
  }

  Future<void> _open(CoreApp app) async {
    try { await app.launch(); }
    catch (error) { if (mounted) setState(() => _error = error.toString()); }
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Midwest24 Core', debugShowCheckedModeBanner: false,
        theme: CoreTheme.light(), darkTheme: CoreTheme.dark(), themeMode: ThemeMode.system,
        home: _restoringSession
            ? const Scaffold(body: Center(child: CircularProgressIndicator(semanticsLabel: 'Checking your session')))
            : _signedIn ? _home() : _welcome(),
      );

  Widget _welcome() => Scaffold(
        body: SafeArea(child: Center(child: ConstrainedBox(constraints: const BoxConstraints(maxWidth: 560), child: Padding(
          padding: const EdgeInsets.all(24),
          child: SingleChildScrollView(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
            _mark(104), const SizedBox(height: 24),
            Text('Midwest24 Core', style: Theme.of(context).textTheme.headlineLarge, textAlign: TextAlign.center),
            const SizedBox(height: 12),
            Text('Sign in with your Midwest24 account.', style: Theme.of(context).textTheme.bodyLarge, textAlign: TextAlign.center),
            const SizedBox(height: 28),
            Card(child: Padding(padding: const EdgeInsets.all(20), child: Column(children: const [
              _Promise(icon: Icons.lock_outline, text: 'Sign in once with Midwest24 Core Identity'),
              _Promise(icon: Icons.open_in_new, text: 'Open each app with its own protections'),
            ]))),
            const SizedBox(height: 22),
            SizedBox(width: double.infinity, child: FilledButton.icon(onPressed: _signingIn ? null : _signIn, icon: const Icon(Icons.lock_open), label: const Padding(padding: EdgeInsets.all(8), child: Text('Sign in with Midwest24 Identity')))),
            if (_error != null) ...[const SizedBox(height: 16), Text(_error!, style: TextStyle(color: Theme.of(context).colorScheme.error), textAlign: TextAlign.center)],
          ])),
        )))),
      );

  Widget _home() => Scaffold(
        appBar: AppBar(title: Row(children: [_mark(38), const SizedBox(width: 12), const Text('Midwest24 Core')]), actions: [IconButton(tooltip: 'Account', onPressed: () => setState(() => _section = 1), icon: const Icon(Icons.person_outline))]),
        body: SafeArea(child: IndexedStack(index: _section, children: [_library(), _account()])),
        bottomNavigationBar: NavigationBar(selectedIndex: _section, onDestinationSelected: (value) => setState(() => _section = value), destinations: [NavigationDestination(icon: Icon(Icons.apps_outlined), selectedIcon: Icon(Icons.apps), label: _grants?.enterpriseWork == true ? 'Work' : 'Library'), NavigationDestination(icon: Icon(Icons.person_outline), selectedIcon: Icon(Icons.person), label: 'Account')]),
      );

  Widget _library() {
    final enterprise = coreApps.singleWhere((app) => app.name == 'Enterprise');
    final grants = _grants;
    if (grants != null) {
      final apps = coreApps.where((app) =>
          grants.applicationHosts.contains(Uri.parse(app.url).host) &&
          (!grants.enterpriseWork || app != enterprise));
      return ListView(
        padding: const EdgeInsets.all(20),
        children: [
          if (grants.enterpriseWork) ...[
            _sectionTitle('Enterprise Work', 'Open your assigned work and jobs in Enterprise.'),
            const SizedBox(height: 16),
            FilledButton.icon(
              onPressed: () => _open(enterprise),
              icon: const Icon(Icons.open_in_new),
              label: const Text('Open Enterprise Work in browser'),
            ),
          ],
          if (apps.isNotEmpty) ...[
            const SizedBox(height: 20),
            Text('Applications', style: Theme.of(context).textTheme.titleLarge),
            for (final app in apps)
              ListTile(title: Text(app.name), onTap: () => _open(app)),
          ],
          if (!grants.enterpriseWork && apps.isEmpty)
            const Text('No applications are assigned to this account.'),
          if (_error != null) Text(_error!),
        ],
      );
    }
    return ListView(
      padding: const EdgeInsets.all(20),
      children: [
        _sectionTitle(
          'Application access unavailable',
          'Open Enterprise in your browser to continue with your existing access.',
        ),
        const SizedBox(height: 20),
        FilledButton.icon(
          onPressed: () => _open(enterprise),
          icon: const Icon(Icons.open_in_new),
          label: const Text('Open Enterprise in browser'),
        ),
        if (_error != null)
          Padding(
            padding: const EdgeInsets.only(top: 12),
            child: Text(_error!, style: TextStyle(color: Theme.of(context).colorScheme.error)),
          ),
      ],
    );
  }

  Widget _account() => ListView(padding: const EdgeInsets.all(20), children: [_sectionTitle('Account', 'Your Midwest24 Core session and app preferences.'), const SizedBox(height: 16), Card(child: Column(children: [const ListTile(leading: Icon(Icons.verified_user_outlined), title: Text('Authentik session'), subtitle: Text('Protected by Midwest24 Core Identity')), SwitchListTile(secondary: const Icon(Icons.fingerprint), title: const Text('Biometric unlock'), subtitle: const Text('Use your phone fingerprint or face to unlock this app.'), value: _biometricEnabled, onChanged: _setBiometrics), const ListTile(leading: Icon(Icons.dark_mode_outlined), title: Text('Appearance'), subtitle: Text('Follows your phone setting')), const ListTile(leading: Icon(Icons.info_outline), title: Text('Version'), subtitle: Text('0.1.0 · launcher shell'))])), const SizedBox(height: 18), OutlinedButton.icon(onPressed: () async { await _auth.signOut(); if (mounted) setState(() { _grants = null; _section = 0; _biometricEnabled = false; _signedIn = false; }); }, icon: const Icon(Icons.logout), label: const Text('Sign out'))]);

  Widget _sectionTitle(String title, String subtitle) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(title, style: Theme.of(context).textTheme.headlineMedium), const SizedBox(height: 6), Text(subtitle)]);
  Widget _mark(double size) => Container(width: size, height: size, padding: const EdgeInsets.all(6), decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(size * .24), boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: .12), blurRadius: 12)]), child: Image.asset('assets/branding/midwest24-core-identity-icon.png', semanticLabel: 'Midwest24 Core Identity'));
}

class _Promise extends StatelessWidget {
  const _Promise({required this.icon, required this.text});
  final IconData icon; final String text;
  @override
  Widget build(BuildContext context) => Padding(padding: const EdgeInsets.symmetric(vertical: 8), child: Row(children: [Icon(icon, color: Theme.of(context).colorScheme.secondary), const SizedBox(width: 12), Expanded(child: Text(text))]));
}
