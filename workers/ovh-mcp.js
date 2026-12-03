// OVH MCP — Worker. Secrets: OVH_APP_KEY, OVH_APP_SECRET, OVH_CONSUMER_KEY, MCP_TOKEN
const SERVER = "ovh";
const BASE = "https://eu.api.ovh.com/1.0";
async function sha1hex(s) {
  const h = await crypto.subtle.digest("SHA-1", new TextEncoder().encode(s));
  return [...new Uint8Array(h)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
async function ovh(env, method, path, body) {
  const url = BASE + path;
  const ts = (await (await fetch(BASE + "/auth/time")).text()).trim();
  const payload = body ? JSON.stringify(body) : "";
  const sig = "$1$" + (await sha1hex([env.OVH_APP_SECRET, env.OVH_CONSUMER_KEY, method, url, payload, ts].join("+")));
  const r = await fetch(url, {
    method,
    headers: { "X-Ovh-Application": env.OVH_APP_KEY, "X-Ovh-Consumer": env.OVH_CONSUMER_KEY, "X-Ovh-Timestamp": ts, "X-Ovh-Signature": sig, "content-type": "application/json" },
    body: body ? payload : undefined,
  });
  const txt = await r.text();
  if (!r.ok) throw new Error(r.status + " " + txt);
  return txt ? JSON.parse(txt) : { ok: true };
}
const D = (x) => encodeURIComponent(x);
const TOOLS = {
  ovh_list_domains: { d: "List all domains in the OVH account", p: {}, run: (e) => ovh(e, "GET", "/domain") },
  ovh_domain_info: { d: "Domain details (owner, state, expiry...)", p: { domain: "string" }, run: (e, a) => ovh(e, "GET", `/domain/${D(a.domain)}`) },
  ovh_service_info: { d: "Service info: creation, expiration, renewal mode", p: { domain: "string" }, run: (e, a) => ovh(e, "GET", `/domain/${D(a.domain)}/serviceInfos`) },
  ovh_list_zones: { d: "List DNS zones", p: {}, run: (e) => ovh(e, "GET", "/domain/zone") },
  ovh_zone_records: { d: "List record IDs of a DNS zone, optional fieldType", p: { zone: "string", field_type: "string?" }, run: (e, a) => ovh(e, "GET", `/domain/zone/${D(a.zone)}/record${a.field_type ? "?fieldType=" + D(a.field_type) : ""}`) },
  ovh_zone_record: { d: "One DNS record", p: { zone: "string", id: "string" }, run: (e, a) => ovh(e, "GET", `/domain/zone/${D(a.zone)}/record/${a.id}`) },
  ovh_name_servers: { d: "Nameservers of a domain", p: { domain: "string" }, run: (e, a) => ovh(e, "GET", `/domain/${D(a.domain)}/nameServer`) },
  ovh_set_renewal: { d: "Set renewal mode. body = JSON string for /serviceInfos renew e.g. {\"renew\":{\"automatic\":true}}", p: { domain: "string", body: "string" }, run: (e, a) => ovh(e, "PUT", `/domain/${D(a.domain)}/serviceInfos`, jp(a.body)) },
  ovh_get: { d: "Generic read-only GET on the OVH API, path like /me", p: { path: "string" }, run: (e, a) => ovh(e, "GET", a.path) },
};

const schema = (p) => ({
  type: "object",
  properties: Object.fromEntries(Object.entries(p).map(([k]) => [k, { type: "string" }])),
  required: Object.entries(p).filter(([, v]) => !v.endsWith("?")).map(([k]) => k),
});
const jp = (x) => (typeof x === "string" ? JSON.parse(x) : x || {});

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
