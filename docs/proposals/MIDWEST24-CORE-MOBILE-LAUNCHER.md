# Midwest24 Core mobile launcher architecture

**Status:** Proposed architecture; no mobile launcher has been released.

## Goal

Provide one Midwest24 Core phone application that signs in through Authentik,
shows only the applications the signed-in person may use, and opens those
applications without repeatedly asking for the Midwest24 password. The launcher
does not merge application roles, share bearer tokens between products, or
bypass Cloudflare Access and each product's own authorization.

## Flow chart

```mermaid
flowchart TD
    U[User opens Midwest24 Core] --> F[Flutter application]
    F -->|Authorization Code + PKCE| B[Android system browser]
    B --> A[Midwest24 Core Identity / Authentik]
    A -->|authorization code| F
    F --> S[Encrypted Android token storage]
    F -->|access token| API[Midwest24 Core Launcher API]
    API --> V[Validate issuer, audience, signature, expiry]
    V --> C[Authorized application catalog]
    C --> F
    F --> T{User selects an application}

    T -->|Native OIDC product| O[System browser or verified app link]
    O --> A
    T -->|Cloudflare-protected web product| CF[Cloudflare Access]
    CF -->|automatic redirect| A
    A --> CF
    CF --> P[Selected Midwest24 Core product]
    T -->|TrueNAS administration| TNC[TrueNAS Connect]
    TNC --> TS[Tailscale approved subnet route]
    TS --> TN[TrueNAS Goldeye]

    G[Forgejo source and Actions] --> R[Private Forgejo container registry]
    R --> AR[Arcane deployment control]
    AR --> TR[TrueNAS application containers]
    TR --> API
```

## Component choices

- **Flutter:** one Android-first application using the visual and accessibility
  patterns already established by Midwest24 Coaching.
- **`flutter_appauth`:** native Authorization Code with PKCE. The mobile client
  is public and contains no client secret.
- **`flutter_secure_storage`:** stores the refresh token in Android encrypted
  storage. Logout deletes tokens but does not alter application data.
- **System browser or Chrome Custom Tabs:** retains the Authentik browser
  session and Cloudflare application cookies. An embedded WebView is excluded
  because it creates a separate cookie store and makes SSO less reliable.
- **Launcher API:** a small owner-controlled service that validates the mobile
  token and returns an application catalog filtered for that identity. The
  catalog is derived from the governed Midwest24 system registry and explicit
  Authentik authorization; the phone never receives an administrative API
  token.
- **Cloudflare Access:** remains the edge control for protected web services.
  Each Access application should allow the existing **Midwest24 Core Identity**
  provider and automatically redirect to it. Cloudflare sessions remain
  application-specific.
- **TrueNAS Connect plus Tailscale:** the TrueNAS phone tile opens TrueNAS
  Connect. The direct TrueNAS Web UI is a fallback because its WebSocket session
  is closed when Android suspends Chrome.
- **Forgejo, private registry, and Arcane:** build and deploy the launcher API
  and related containers. Arcane is a deployment control, not part of the phone
  authentication path and receives no user tokens.

## Session behavior

The Flutter app keeps its own Authentik OIDC session by refreshing a short-lived
access token with the encrypted refresh token. When a web application opens,
the system browser reuses its existing Authentik cookie. Cloudflare Access may
still create or renew a separate cookie for that hostname, and a product may
still require its own local recovery or encryption credential. The launcher
therefore reduces repeated credential entry without claiming that every product
shares one universal session.

## Security boundaries

- Register a separate public OIDC client named **Midwest24 Core Mobile** with an
  exact redirect URI and the scopes `openid profile email offline_access`.
- Return only applications the current identity is authorized to open.
- Keep TrueNAS, Systems, Manual, Records, and other owner-only applications out
  of Family responses unless their scope is separately approved.
- Never place an Authentik client secret, Cloudflare token, TrueNAS API key,
  refresh token, or application credential in Flutter source, Git, logs, or
  documentation.
- Do not share one application's access token with another application.
- Preserve application-specific roles and audit records.

## Delivery sequence

1. Register the public Authentik PKCE client and verify discovery endpoints.
2. Implement sign-in, encrypted refresh, logout, and expired-session recovery.
3. Implement the filtered launcher API and compare every returned tile against
   Authentik policy results and the system registry.
4. Open web products in system Custom Tabs and verify Authentik session reuse.
5. Route TrueNAS to TrueNAS Connect and test background-and-return behavior.
6. Build, analyze, test, and release through Forgejo Actions, the private
   registry, and Arcane using the Coaching release pattern.

An APK, backend deployment, and physical-phone acceptance are future work. This
document is an architecture decision and must not be represented as a released
application.
