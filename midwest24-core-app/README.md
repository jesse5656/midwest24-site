# Midwest24 Core mobile

This is the Android-first Midwest24 Core launcher. It signs in through
Authentik using Authorization Code with PKCE, stores refresh state in Android
secure storage, and displays an authorized application catalog. The seed
includes the Midwest24 Core services represented in Authentik: Files, Records,
Automation, Board, Cameras, Code, Convert, Dashboard, Documents, Drive,
Enterprise, Institute, Manual, Sign, Vault, Workspace, Coaching, Curriculum,
Diagrams, Notes, Photos, and Midwest24 Core Admin, plus the Midwest24 Core VPN
entry.

The current source is a launcher review candidate. After sign-in, application
access stays unavailable until the launcher API can verify each grant. Use
**Open Enterprise in browser** to continue under the site’s own sign-in and
permissions. The app does not present the seed as an authorized library. The production API must replace the seed
with the Midwest24 system registry plus the live Authentik authorization result,
and must fail closed when either source is unavailable.

## Production Authentik client

The production public client is registered in Authentik as application slug
`midwest24-core-mobile`. It uses Authorization Code with PKCE, the exact
redirect URI `com.midwest24.core:/oauth2redirect`, and the scopes `openid`,
`profile`, `email`, and `offline_access`. Its public client ID is compiled into
`lib/services/auth_service.dart`; no client secret is used or stored.

The **Midwest24 Core VPN** tile opens `https://vpn.midwest24.com/`. That address
is the Midwest24 launcher address; Tailscale authentication itself remains on
Tailscale's hosted control plane and uses the Authentik custom OIDC callback
`https://login.tailscale.com/a/oauth_response`.

Add Android AppAuth redirect handling for the same URI before building an APK.
The app opens destination services through the system browser or verified app
links. It does not share application bearer tokens.

## Build and verify

Run `flutter pub get`, `flutter analyze`, `flutter test`, and then build a
debug APK for phone review. The first release acceptance must cover sign-in,
dark mode, search, app launch, app switching, sign-out, expired-session
recovery, and owner-only visibility.

This app is not production-ready until the Authentik client, launcher API,
Android redirect configuration, physical-phone acceptance, and release signing
are complete.

## Entitlement client review

Set `M24_CORE_ENTITLEMENTS_URL` at build time to the approved HTTPS gateway
endpoint. The client makes a GET with the Core access token and expects a JSON
object containing `enterpriseWork` (boolean) and `applicationHosts` (array of
registry hostnames). The endpoint must verify the token and resolve live per-user
grants. The client disables redirects and matches returned hosts against
existing launcher destinations. An absent or unavailable endpoint uses the
protected Enterprise browser fallback. No production entitlement endpoint is
configured in this checkout.

## Android App Bundle signing

Keep the approved Play upload keystore outside the repository. On the release
workstation, configure the ignored `android/key.properties` with `storeFile`,
`storePassword`, `keyAlias` and `keyPassword`. Without this file the release
bundle is unsigned. The debug signing key is only used for debug builds.
Build the release with `flutter build appbundle --release --build-number <version-code>`
and verify its signature against the registered upload certificate before
submission.
