export default {
  async fetch(request, env) {
    const url = new URL(request.url);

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

    return env.ASSETS.fetch(request);
  },
};
