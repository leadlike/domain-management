// Cloudflare Worker : sert uniquement le préfixe public/ du bucket R2.
// Supporte GET, HEAD et Range (206), exigés par Apple Podcasts.
export default {
  async fetch(request, env) {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", { status: 405 });
    }

    const url = new URL(request.url);
    const path = url.pathname.replace(/^\/+/, "");
    // Aucun encodage, aucune remontée de dossier, aucun antislash ni octet nul : les clés publiques sont simples.
    if (!path || path.includes("..") || /[%\\\u0000]/.test(path) || path.includes("//")) {
      return new Response("Not Found", { status: 404 });
    }
    const key = `public/${path}`;

    const rangeHeader = request.headers.get("range");
    const object =
      request.method === "HEAD" && !rangeHeader
        ? await env.HALOMOT_BUCKET.head(key)
        : await env.HALOMOT_BUCKET.get(key, {
            range: rangeHeader ? request.headers : undefined,
          });

    if (!object) return new Response("Not Found", { status: 404 });

    const headers = new Headers();
    object.writeHttpMetadata(headers);
    headers.set("etag", object.httpEtag);
    headers.set("Accept-Ranges", "bytes");
    headers.set("Access-Control-Allow-Origin", "*");

    if (key.endsWith(".xml")) {
      headers.set("Content-Type", "application/rss+xml; charset=utf-8");
      headers.set("Cache-Control", "public, max-age=300");
    } else if (key.endsWith(".mp3")) {
      headers.set("Content-Type", "audio/mpeg");
      headers.set("Cache-Control", "public, max-age=86400");
    } else if (key.endsWith(".mp4")) {
      headers.set("Content-Type", "video/mp4");
      headers.set("Cache-Control", "public, max-age=86400");
    }

    if (rangeHeader && object.range) {
      const { offset, length } = object.range;
      const end = offset + length - 1;
      headers.set("Content-Range", `bytes ${offset}-${end}/${object.size}`);
      headers.set("Content-Length", String(length));
      return new Response(request.method === "HEAD" ? null : object.body, {
        status: 206,
        headers,
      });
    }

    headers.set("Content-Length", String(object.size));
    return new Response(request.method === "HEAD" ? null : object.body, {
      status: 200,
      headers,
    });
  },
};
