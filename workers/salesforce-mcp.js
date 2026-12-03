// Salesforce MCP — Worker. Secrets: SF_CLIENT_ID, SF_CLIENT_SECRET, MCP_TOKEN. Variable: SF_DOMAIN (https://<mydomain>.my.salesforce.com)
const SERVER = "salesforce";
const API = "/services/data/v62.0";
let TOK = null, EXP = 0;
async function token(env) {
  if (TOK && Date.now() < EXP) return TOK;
  const r = await fetch(env.SF_DOMAIN + "/services/oauth2/token", {
    method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "client_credentials", client_id: env.SF_CLIENT_ID, client_secret: env.SF_CLIENT_SECRET }),
  });
  const j = await r.json();
  if (!r.ok) throw new Error("auth " + r.status + " " + JSON.stringify(j));
  TOK = j.access_token; EXP = Date.now() + 25 * 60 * 1000;
  return TOK;
}
async function sf(env, method, path, body) {
  const r = await fetch(env.SF_DOMAIN + path, {
    method, headers: { authorization: "Bearer " + (await token(env)), "content-type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const t = await r.text();
  if (!r.ok) throw new Error(r.status + " " + t);
  return t ? JSON.parse(t) : { ok: true };
}
const E = encodeURIComponent;
const TOOLS = {
  sf_query: { d: "Run a SOQL query (read only)", p: { soql: "string" }, run: (e, a) => sf(e, "GET", `${API}/query?q=${E(a.soql)}`) },
  sf_describe_global: { d: "List all objects of the org", p: {}, run: (e) => sf(e, "GET", `${API}/sobjects`) },
  sf_describe: { d: "Describe one object (fields, record types)", p: { object: "string" }, run: (e, a) => sf(e, "GET", `${API}/sobjects/${E(a.object)}/describe`) },
  sf_get: { d: "Read one record by id", p: { object: "string", id: "string" }, run: (e, a) => sf(e, "GET", `${API}/sobjects/${E(a.object)}/${E(a.id)}`) },
  sf_create: { d: "Create a record. body = JSON string of fields", p: { object: "string", body: "string" }, run: (e, a) => sf(e, "POST", `${API}/sobjects/${E(a.object)}`, jp(a.body)) },
  sf_update: { d: "Update a record. body = JSON string of fields", p: { object: "string", id: "string", body: "string" }, run: (e, a) => sf(e, "PATCH", `${API}/sobjects/${E(a.object)}/${E(a.id)}`, jp(a.body)) },
  sf_limits: { d: "API limits and current usage of the org", p: {}, run: (e) => sf(e, "GET", `${API}/limits`) },
  sf_org_info: { d: "Org and API user info (which org am I on?)", p: {}, run: async (e) => ({ org: (await sf(e, "GET", `${API}/query?q=${E("SELECT Id, Name, OrganizationType, IsSandbox, InstanceName FROM Organization")}`)).records, domain: e.SF_DOMAIN }) },
  sf_get_raw: { d: "Generic read-only GET, path like /services/data/v62.0/...", p: { path: "string" }, run: (e, a) => sf(e, "GET", a.path) },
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
