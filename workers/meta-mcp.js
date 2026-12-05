// Meta MCP — Worker (Facebook Page + Instagram). Secrets: META_PAGE_TOKEN (Page access token), META_PAGE_ID, META_IG_USER_ID (optional), MCP_TOKEN
const SERVER = "meta";
const G = "https://graph.facebook.com/v21.0";
async function graph(env, method, path, params) {
  const body = new URLSearchParams({ ...params, access_token: env.META_PAGE_TOKEN });
  const url = G + path + (method === "GET" ? "?" + body : "");
  const r = await fetch(url, { method, body: method === "GET" ? undefined : body });
  const txt = await r.text();
  if (!r.ok) throw new Error(r.status + " " + txt);
  return JSON.parse(txt);
}
// backdated_time: ISO 8601 with offset, e.g. 2012-01-12T21:08:00+02:00. granularity: year|month|day|hour|min|none
const TOOLS = {
  fb_whoami: { d: "Check the Page token (page id, name)", p: {}, run: (e) => graph(e, "GET", "/" + e.META_PAGE_ID, { fields: "id,name,link,fan_count" }) },
  fb_post_photo: { d: "Publish a photo post on the Facebook Page, optionally backdated. image_url must be public.", p: { image_url: "string", message: "string", backdated_time: "string?", backdated_time_granularity: "string?" },
    run: (e, a) => graph(e, "POST", `/${e.META_PAGE_ID}/photos`, { url: a.image_url, message: a.message, published: "true", ...(a.backdated_time ? { backdated_time: a.backdated_time, backdated_time_granularity: a.backdated_time_granularity || "min" } : {}) }) },
  fb_post_link: { d: "Publish a link post on the Facebook Page, optionally backdated.", p: { link: "string", message: "string", backdated_time: "string?", backdated_time_granularity: "string?" },
    run: (e, a) => graph(e, "POST", `/${e.META_PAGE_ID}/feed`, { link: a.link, message: a.message, ...(a.backdated_time ? { backdated_time: a.backdated_time, backdated_time_granularity: a.backdated_time_granularity || "min" } : {}) }) },
  fb_list_posts: { d: "Recent posts of the Page", p: { limit: "string?" }, run: (e, a) => graph(e, "GET", `/${e.META_PAGE_ID}/posts`, { fields: "id,created_time,message,permalink_url", limit: a.limit || "10" }) },
  ig_publish_photo: { d: "Publish a photo on the linked Instagram professional account. image_url must be a public JPEG. Instagram cannot be backdated: put the date in the caption.", p: { image_url: "string", caption: "string" },
    run: async (e, a) => {
      const c = await graph(e, "POST", `/${e.META_IG_USER_ID}/media`, { image_url: a.image_url, caption: a.caption });
      return graph(e, "POST", `/${e.META_IG_USER_ID}/media_publish`, { creation_id: c.id });
    } },
  ig_whoami: { d: "Check the Instagram account linked to the Page", p: {}, run: (e) => graph(e, "GET", "/" + e.META_IG_USER_ID, { fields: "id,username,media_count" }) },
};

const schema = (p) => ({
  type: "object",
  properties: Object.fromEntries(Object.entries(p).map(([k]) => [k, { type: "string" }])),
  required: Object.entries(p).filter(([, v]) => !v.endsWith("?")).map(([k]) => k),
});

export default {
  async fetch(req, env) {
    if (req.headers.get("authorization") !== "Bearer " + env.MCP_TOKEN) return new Response("unauthorized", { status: 401 });
    if (req.method !== "POST") return new Response("MCP endpoint", { status: 405 });
    const m = await req.json();
    const reply = (result) => Response.json({ jsonrpc: "2.0", id: m.id, result });
    const fail = (message) => Response.json({ jsonrpc: "2.0", id: m.id, error: { code: -32000, message } });
    if (m.method === "initialize") return reply({ protocolVersion: "2025-03-26", capabilities: { tools: {} }, serverInfo: { name: SERVER, version: "1.0.0" } });
    if (m.method?.startsWith("notifications/")) return new Response(null, { status: 202 });
    if (m.method === "tools/list") return reply({ tools: Object.entries(TOOLS).map(([name, t]) => ({ name, description: t.d, inputSchema: schema(t.p) })) });
    if (m.method === "tools/call") {
      const t = TOOLS[m.params.name];
      if (!t) return fail("unknown tool");
      try {
        const out = await t.run(env, m.params.arguments || {});
        return reply({ content: [{ type: "text", text: JSON.stringify(out) }] });
      } catch (e) {
        return reply({ isError: true, content: [{ type: "text", text: String(e.message) }] });
      }
    }
    return fail("unsupported method");
  },
};
