// Google Admin MCP — Cloudflare Worker (remote MCP, JSON-RPC over HTTP POST)
// Secrets: SA_KEY (service account JSON), MCP_TOKEN (bearer token), ADMIN_EMAIL (impersonated admin)
const SCOPES = [
  "https://www.googleapis.com/auth/admin.directory.user",
  "https://www.googleapis.com/auth/admin.directory.group",
  "https://www.googleapis.com/auth/admin.directory.domain",
  "https://www.googleapis.com/auth/admin.directory.orgunit",
].join(" ");

const b64u = (b) => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/=/g, "").replace(/\+/g, "-").replace(/\//g, "_");
const enc = (s) => new TextEncoder().encode(s);

async function accessToken(env) {
  const key = JSON.parse(env.SA_KEY);
  const now = Math.floor(Date.now() / 1000);
  const head = b64u(enc(JSON.stringify({ alg: "RS256", typ: "JWT" })));
  const claim = b64u(enc(JSON.stringify({
    iss: key.client_email, sub: env.ADMIN_EMAIL, scope: SCOPES,
    aud: "https://oauth2.googleapis.com/token", iat: now, exp: now + 3600,
  })));
  const pem = key.private_key.replace(/-----[^-]+-----/g, "").replace(/\s/g, "");
  const der = Uint8Array.from(atob(pem), (c) => c.charCodeAt(0));
  const k = await crypto.subtle.importKey("pkcs8", der, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  const sig = b64u(await crypto.subtle.sign("RSASSA-PKCS1-v1_5", k, enc(`${head}.${claim}`)));
  const r = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer", assertion: `${head}.${claim}.${sig}` }),
  });
  const j = await r.json();
  if (!j.access_token) throw new Error("token: " + JSON.stringify(j));
  return j.access_token;
}

async function g(env, method, path, body) {
  const t = await accessToken(env);
  const r = await fetch("https://admin.googleapis.com/admin/directory/v1" + path, {
    method, headers: { authorization: "Bearer " + t, "content-type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const txt = await r.text();
  if (!r.ok) throw new Error(r.status + " " + txt);
  return txt ? JSON.parse(txt) : { ok: true };
}

const TOOLS = {
  list_domains: { d: "List all domains and domain aliases", p: {}, run: (e) => g(e, "GET", "/customer/my_customer/domains") },
  list_users: { d: "List users (optional query)", p: { query: "string?" }, run: (e, a) => g(e, "GET", `/users?customer=my_customer&maxResults=200${a.query ? "&query=" + encodeURIComponent(a.query) : ""}`) },
  get_user: { d: "Get a user with aliases", p: { user: "string" }, run: (e, a) => g(e, "GET", `/users/${encodeURIComponent(a.user)}`) },
  list_aliases: { d: "List aliases of a user", p: { user: "string" }, run: (e, a) => g(e, "GET", `/users/${encodeURIComponent(a.user)}/aliases`) },
  add_alias: { d: "Add an alias to a user", p: { user: "string", alias: "string" }, run: (e, a) => g(e, "POST", `/users/${encodeURIComponent(a.user)}/aliases`, { alias: a.alias }) },
  delete_alias: { d: "Delete an alias of a user", p: { user: "string", alias: "string" }, run: (e, a) => g(e, "DELETE", `/users/${encodeURIComponent(a.user)}/aliases/${encodeURIComponent(a.alias)}`) },
  list_groups: { d: "List groups", p: {}, run: (e) => g(e, "GET", "/groups?customer=my_customer&maxResults=200") },
  list_group_members: { d: "List members of a group", p: { group: "string" }, run: (e, a) => g(e, "GET", `/groups/${encodeURIComponent(a.group)}/members`) },
  add_domain_alias: { d: "Add a domain alias", p: { alias: "string", parent: "string" }, run: (e, a) => g(e, "POST", "/customer/my_customer/domainaliases", { domainAliasName: a.alias, parentDomainName: a.parent }) },
};


const schema = (p) => ({
  type: "object",
  properties: Object.fromEntries(Object.entries(p).map(([k, v]) => [k, { type: "string" }])),
  required: Object.entries(p).filter(([, v]) => !v.endsWith("?")).map(([k]) => k),
});

export default {
  async fetch(req, env) {
    if (req.headers.get("authorization") !== "Bearer " + env.MCP_TOKEN) return new Response("unauthorized", { status: 401 });
    if (req.method !== "POST") return new Response("MCP endpoint", { status: 405 });
    const m = await req.json();
    const reply = (result) => Response.json({ jsonrpc: "2.0", id: m.id, result });
    const fail = (message) => Response.json({ jsonrpc: "2.0", id: m.id, error: { code: -32000, message } });
    if (m.method === "initialize") return reply({ protocolVersion: "2025-03-26", capabilities: { tools: {} }, serverInfo: { name: "google-admin", version: "1.0.0" } });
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
