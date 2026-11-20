export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.hostname === "www.midwest24.com") {
      url.hostname = "midwest24.com";
      return Response.redirect(url.toString(), 301);
    }

    return env.ASSETS.fetch(request);
  },
};
