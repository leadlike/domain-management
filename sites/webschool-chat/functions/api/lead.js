import { cleanLead, EMAIL_RE, sameOrigin, json } from "../_lib.js";

// Salesforce org WebSchool (production). Public identifier used by Web-to-Lead forms.
const OID = "00D4J000000G4y8";
const URL_WEB2LEAD = "https://webto.salesforce.com/servlet/servlet.WebToLead?encoding=UTF-8";
// Custom field ids on Lead (Tooling API, 2026-12-03).
const IDS = {
  program: "00N4J00000FDsD1",
  spoken_language: "00N4J00000FDsCI",
  training_language: "00N4J00000FDsCN",
  location: "00N4J00000FDsCS",
  year_of_alya: "00N4J00000FDsCX",
  ole_hadash: "00N4J00000FF5dA",
  preference: "00N4J00000J53so",
  url_src: "00N4J00000IrFib",
};

export async function onRequestPost({ request }) {
  if (!sameOrigin(request)) return json({ error: "forbidden" }, 403);
  let body;
  try {
    const text = await request.text();
    if (text.length > 10000) return json({ error: "too_large" }, 413);
    body = JSON.parse(text);
  } catch { return json({ error: "bad_request" }, 400); }

  if (body.hp) return json({ ok: true }); // honeypot: silently drop bots
  const l = cleanLead(body.lead);
  if (!l.last_name || !EMAIL_RE.test(l.email)) return json({ error: "invalid" }, 400);

  const p = new URLSearchParams();
  p.set("oid", OID);
  p.set("lead_source", "Web");
  p.set("first_name", l.first_name);
  p.set("last_name", l.last_name);
  p.set("email", l.email);
  if (l.phone) p.set("phone", l.phone);
  p.set("description", ("[Chat web WebSchool] " + l.summary).trim());
  p.set(IDS.url_src, "web-chat");
  if (l.program) p.set(IDS.program, l.program);
  if (l.spoken_language) p.set(IDS.spoken_language, l.spoken_language);
  if (l.training_language) p.set(IDS.training_language, l.training_language);
  if (l.location) p.set(IDS.location, l.location);
  if (l.preference) p.set(IDS.preference, l.preference);
  if (l.year_of_alya) p.set(IDS.year_of_alya, l.year_of_alya);
  if (l.ole_hadash) p.set(IDS.ole_hadash, "1");

  try {
    const r = await fetch(URL_WEB2LEAD, {
      method: "POST",
      headers: { "content-type": "application/x-www-form-urlencoded" },
      body: p.toString(),
      redirect: "manual",
    });
    // Salesforce answers 200 or a redirect; anything else is a failure.
    if (r.status >= 400) return json({ error: "salesforce", status: r.status }, 502);
  } catch { return json({ error: "salesforce" }, 502); }
  return json({ ok: true });
}
