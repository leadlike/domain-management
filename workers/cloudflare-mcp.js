// Cloudflare MCP — Worker. Secrets: CF_API_TOKEN, MCP_TOKEN
const SERVER = "cloudflare";
async function cf(env, method, path, body) {
  const r = await fetch("https://api.cloudflare.com/client/v4" + path, {
    method, headers: { authorization: "Bearer " + env.CF_API_TOKEN, "content-type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const j = await r.json();
  if (!r.ok || j.success === false) throw new Error(r.status + " " + JSON.stringify(j.errors));
  return j.result;
}
const TOOLS = {
  cf_list_zones: { d: "List Cloudflare zones (domains)", p: {}, run: (e) => cf(e, "GET", "/zones?per_page=50") },
  cf_list_dns: { d: "List DNS records of a zone", p: { zone_id: "string" }, run: (e, a) => cf(e, "GET", `/zones/${a.zone_id}/dns_records?per_page=200`) },
  cf_create_dns: { d: "Create a DNS record. body = JSON string {type,name,content,ttl,proxied,priority}", p: { zone_id: "string", body: "string" }, run: (e, a) => cf(e, "POST", `/zones/${a.zone_id}/dns_records`, jp(a.body)) },
  cf_update_dns: { d: "Update a DNS record. body = JSON string with fields to set", p: { zone_id: "string", record_id: "string", body: "string" }, run: (e, a) => cf(e, "PATCH", `/zones/${a.zone_id}/dns_records/${a.record_id}`, jp(a.body)) },
  cf_delete_dns: { d: "Delete a DNS record", p: { zone_id: "string", record_id: "string" }, run: (e, a) => cf(e, "DELETE", `/zones/${a.zone_id}/dns_records/${a.record_id}`) },
  cf_zone_settings: { d: "Read all settings of a zone (SSL, HSTS, DNSSEC...)", p: { zone_id: "string" }, run: (e, a) => cf(e, "GET", `/zones/${a.zone_id}/settings`) },
  cf_dnssec: { d: "Read DNSSEC status of a zone", p: { zone_id: "string" }, run: (e, a) => cf(e, "GET", `/zones/${a.zone_id}/dnssec`) },
  cf_registrar_domains: { d: "List domains registered at Cloudflare Registrar (needs account_id)", p: { account_id: "string" }, run: (e, a) => cf(e, "GET", `/accounts/${a.account_id}/registrar/domains`) },
  cf_pages_list: { d: "List Cloudflare Pages projects (sites)", p: { account_id: "string" }, run: (e, a) => cf(e, "GET", `/accounts/${a.account_id}/pages/projects`) },
  cf_pages_create: { d: "Create a Pages project linked to a GitHub repo. body = JSON string {name,production_branch,build_config:{build_command,destination_dir},source:{type:'github',config:{owner,repo_name,production_branch}}}", p: { account_id: "string", body: "string" }, run: (e, a) => cf(e, "POST", `/accounts/${a.account_id}/pages/projects`, jp(a.body)) },
  cf_pages_deploy: { d: "Trigger a new deployment of a Pages project (git branch build)", p: { account_id: "string", project: "string" }, run: (e, a) => cf(e, "POST", `/accounts/${a.account_id}/pages/projects/${a.project}/deployments`) },
  cf_pages_deployments: { d: "List deployments of a Pages project", p: { account_id: "string", project: "string" }, run: (e, a) => cf(e, "GET", `/accounts/${a.account_id}/pages/projects/${a.project}/deployments`) },
  cf_pages_add_domain: { d: "Attach a custom domain to a Pages project", p: { account_id: "string", project: "string", domain: "string" }, run: (e, a) => cf(e, "POST", `/accounts/${a.account_id}/pages/projects/${a.project}/domains`, { name: a.domain }) },
  cf_pages_delete: { d: "Delete a Pages project", p: { account_id: "string", project: "string" }, run: (e, a) => cf(e, "DELETE", `/accounts/${a.account_id}/pages/projects/${a.project}`) },
  cf_add_zone: { d: "Add a domain (zone) to Cloudflare. Returns the 2 nameservers to set at the registrar", p: { account_id: "string", name: "string" }, run: (e, a) => cf(e, "POST", `/zones`, { account: { id: a.account_id }, name: a.name, type: "full" }) },
  cf_worker_list: { d: "List Workers scripts of the account", p: { account_id: "string" }, run: (e, a) => cf(e, "GET", `/accounts/${a.account_id}/workers/scripts`) },
  cf_worker_deploy: { d: "Deploy (create or replace) a Worker from ES-module JS code. Existing secrets and variables are kept", p: { account_id: "string", name: "string", code: "string" }, run: async (e, a) => {
    const fd = new FormData();
    fd.append("metadata", new Blob([JSON.stringify({ main_module: "worker.js", compatibility_date: "2025-06-01", keep_bindings: ["secret_text", "plain_text"] })], { type: "application/json" }), "metadata.json");
    fd.append("worker.js", new Blob([a.code], { type: "application/javascript+module" }), "worker.js");
    const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${a.account_id}/workers/scripts/${a.name}`, { method: "PUT", headers: { authorization: "Bearer " + e.CF_API_TOKEN }, body: fd });
    const j = await r.json();
    if (!r.ok || j.success === false) throw new Error(r.status + " " + JSON.stringify(j.errors));
    return { id: j.result.id, modified_on: j.result.modified_on };
  } },
  cf_worker_secret: { d: "Set a secret on a Worker", p: { account_id: "string", name: "string", secret_name: "string", value: "string" }, run: (e, a) => cf(e, "PUT", `/accounts/${a.account_id}/workers/scripts/${a.name}/secrets`, { name: a.secret_name, text: a.value, type: "secret_text" }).then(() => ({ ok: true, secret: a.secret_name })) },
  cf_worker_subdomain: { d: "Enable the workers.dev URL of a Worker", p: { account_id: "string", name: "string" }, run: (e, a) => cf(e, "POST", `/accounts/${a.account_id}/workers/scripts/${a.name}/subdomain`, { enabled: true, previews_enabled: false }) },
  cf_worker_delete: { d: "Delete a Worker", p: { account_id: "string", name: "string" }, run: (e, a) => cf(e, "DELETE", `/accounts/${a.account_id}/workers/scripts/${a.name}`) },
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
