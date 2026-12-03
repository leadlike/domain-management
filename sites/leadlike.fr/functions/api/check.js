// GET /api/check?d=exemple.fr -> { domain, status: "available" | "taken" | "unknown" }
export async function onRequestGet({ request }) {
  const d = (new URL(request.url).searchParams.get("d") || "").trim().toLowerCase();
  const ok = /^(?=.{4,253}$)([a-z0-9-]{1,63}\.)+[a-z]{2,24}$/.test(d);
  const h = { "content-type": "application/json", "cache-control": "no-store" };
  if (!ok) return new Response(JSON.stringify({ domain: d, status: "invalid" }), { status: 400, headers: h });
  let status = "unknown";
  try {
    const r = await fetch("https://rdap.org/domain/" + encodeURIComponent(d), { redirect: "follow" });
    status = r.status === 404 ? "available" : r.status === 200 ? "taken" : "unknown";
  } catch (e) {}
  return new Response(JSON.stringify({ domain: d, status }), { headers: h });
}
