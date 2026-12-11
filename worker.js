export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Public OIDC discovery only; this does not grant tailnet membership.
    if (url.hostname === "midwest24.com" && url.pathname === "/.well-known/webfinger") {
      const headers = {
        "Content-Type": "application/jrd+json; charset=utf-8",
        "Access-Control-Allow-Origin": "*",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
      };
      if (request.method !== "GET" && request.method !== "HEAD") {
        return new Response(null, { status: 405, headers: { ...headers, Allow: "GET, HEAD" } });
      }
      const resources = url.searchParams.getAll("resource");
      const issuerRel = "http://openid.net/specs/connect/1.0/issuer";
      if (resources.length !== 1 || resources[0] !== "acct:jesse@midwest24.com") {
        return new Response(null, { status: resources.length !== 1 ? 400 : 404, headers });
      }
      const rels = url.searchParams.getAll("rel");
      const body = JSON.stringify({
        subject: resources[0],
        links: !rels.length || rels.includes(issuerRel) ? [{
          rel: issuerRel,
          href: "https://auth.midwest24.com/application/o/midwest24-core-vpn/",
        }] : [],
      });
      return new Response(request.method === "HEAD" ? null : body, { headers });
    }

    if (url.pathname === "/coaching-companion") {
      url.pathname = "/coaching-companion/";
      return Response.redirect(url.toString(), 301);
    }

    const marketingRedirects = new Map([
      ["/b/sleep", "/blog/healthy-sleep-and-bedtime-calculator/"],
    ]);
    const marketingTarget = marketingRedirects.get(url.pathname);
    if (marketingTarget) {
      url.pathname = marketingTarget;
      return Response.redirect(url.toString(), 301);
    }

    if (
      url.pathname.startsWith("/coaching-companion/") &&
      request.method !== "GET" &&
      request.method !== "HEAD"
    ) {
      return new Response("Method Not Allowed", {
        status: 405,
        headers: { Allow: "GET, HEAD" },
      });
    }

    if (url.hostname === "www.midwest24.com") {
      url.hostname = "midwest24.com";
      return Response.redirect(url.toString(), 301);
    }

    const brandingRedirects = new Map([
      [
        "/assets/branding/logos/midwest24-core-identity-icon.svg",
        "/assets/branding/products/midwest24-core-identity-login-logo.svg",
      ],
      [
        "/assets/branding/releases/approved-20261029/identity-logo.svg",
        "/assets/branding/products/midwest24-core-identity-login-logo.svg",
      ],
    ]);
    const brandingTarget = brandingRedirects.get(url.pathname);

    if (brandingTarget) {
      url.pathname = brandingTarget;
      return Response.redirect(url.toString(), 301);
    }

    const assetResponse = await env.ASSETS.fetch(request);
    const response = new Response(assetResponse.body, assetResponse);
    response.headers.set(
      "Content-Security-Policy",
      "default-src 'self'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; img-src 'self' data:; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; connect-src 'self'; object-src 'none'",
    );
    response.headers.set("X-Content-Type-Options", "nosniff");
    response.headers.set("X-Frame-Options", "DENY");
    response.headers.set("Referrer-Policy", "strict-origin-when-cross-origin");
    response.headers.set(
      "Permissions-Policy",
      "camera=(), microphone=(), geolocation=(), payment=()",
    );
    return response;
  },
};
