// GET /api/check?d=exemple.fr -> { domain, status: "available" | "taken" | "unknown" }
const RDAP = {
  com: "https://rdap.verisign.com/com/v1/domain/", net: "https://rdap.verisign.com/net/v1/domain/",
  fr: "https://rdap.nic.fr/domain/", org: "https://rdap.publicinterestregistry.org/rdap/domain/",
  io: "https://rdap.identitydigital.services/rdap/domain/", info: "https://rdap.identitydigital.services/rdap/domain/",
};
async function rdap(d) {
  const tld = d.split(".").pop();
  const urls = [(RDAP[tld] || "https://rdap.org/domain/") + d];
  for (const u of urls) {
    try {
      const r = await fetch(u, { headers: { accept: "application/rdap+json" }, redirect: "follow" });
      if (r.status === 404) return "available";
      if (r.status === 200) return "taken";
    } catch (e) {}
  }
  return null;
}
async function doh(d) {
  try {
    const r = await fetch("https://cloudflare-dns.com/dns-query?type=NS&name=" + d, { headers: { accept: "application/dns-json" } });
    const j = await r.json();
    if (j.Status === 3) return "available";
    if (j.Status === 0 && (j.Answer || j.Authority)) return j.Answer ? "taken" : null;
  } catch (e) {}
  return null;
}
export async function onRequestGet({ request }) {
  const d = (new URL(request.url).searchParams.get("d") || "").trim().toLowerCase();
  const h = { "content-type": "application/json", "cache-control": "no-store" };
  if (!/^(?=.{4,253}$)([a-z0-9-]{1,63}\.)+[a-z]{2,24}$/.test(d)) return new Response(JSON.stringify({ domain: d, status: "invalid" }), { status: 400, headers: h });
  const status = (await rdap(d)) || (await doh(d)) || "unknown";
  return new Response(JSON.stringify({ domain: d, status }), { headers: h });
}
