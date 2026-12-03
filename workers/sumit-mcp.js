// SUMIT MCP — Cloudflare Worker (remote MCP, JSON-RPC over HTTP POST)
// Secrets: SUMIT_API_KEY, MCP_TOKEN. Variable: SUMIT_COMPANY_ID
// ---- SUMIT (direct API) ----
async function sumit(env, path, body) {
  const r = await fetch("https://api.sumit.co.il" + path, {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ Credentials: { CompanyID: Number(env.SUMIT_COMPANY_ID), APIKey: env.SUMIT_API_KEY }, ...body }),
  });
  const txt = await r.text();
  if (!r.ok) throw new Error(r.status + " " + txt);
  return JSON.parse(txt);
}
const jp = (x) => (typeof x === "string" ? JSON.parse(x) : x || {});
const TOOLS = {
  sumit_list_documents: { d: "SUMIT: list accounting documents. body = JSON string of extra fields (e.g. dates, DocumentTypes)", p: { body: "string?" }, run: (e, a) => sumit(e, "/accounting/documents/list/", jp(a.body)) },
  sumit_get_document: { d: "SUMIT: get one document by DocumentID", p: { document_id: "string" }, run: (e, a) => sumit(e, "/accounting/documents/getdetails/", { DocumentID: Number(a.document_id) }) },
  sumit_list_customers: { d: "SUMIT: list customers. body = JSON string of extra fields", p: { body: "string?" }, run: (e, a) => sumit(e, "/accounting/customers/list/", jp(a.body)) },
  sumit_create_document: { d: "SUMIT: create an accounting document (invoice etc.). body = JSON string with Details (Type, Customer, IsDraft, SendByEmail, Currency, Language, Description...), Items, VATIncluded. IsDraft true = draft only; IsDraft false = issued for real. Always show the user a draft/summary first and issue only after explicit agreement.", p: { body: "string" }, run: (e, a) => sumit(e, "/accounting/documents/create/", jp(a.body)) },
  sumit_add_expense: { d: "SUMIT: record an expense document. body = JSON string with Supplier, Date, Lines (Item + Amount VAT-inclusive), Payments, Description, ExpenseNumber, IsDraft; optional ExpenseFile (base64) and ExpenseFilename. Use IsDraft true first and confirm with the user before a final one.", p: { body: "string" }, run: (e, a) => sumit(e, "/accounting/documents/addexpense/", jp(a.body)) },
  sumit_send_document: { d: "SUMIT: email an existing document. body = JSON string with DocumentID (or DocumentType+DocumentNumber), EmailAddress, PersonalMessage", p: { body: "string" }, run: (e, a) => sumit(e, "/accounting/documents/send/", jp(a.body)) },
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
    if (m.method === "initialize") return reply({ protocolVersion: "2025-03-26", capabilities: { tools: {} }, serverInfo: { name: "sumit", version: "1.0.0" } });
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
