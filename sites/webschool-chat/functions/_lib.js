// Shared lists: values must match the Salesforce picklists of the Lead object (WebSchool org).
export const PROGRAMS = ["Full Stack","Salesforce","Social Manager","ChatGPT","Ulpan Max","Cyber","Salesforce DEV","Social Media Advanced","Not defined"];
export const SPOKEN = ["French","English","Hebrew","Russian","Arabe","Spanish"];
export const TRAINING = ["French","English","Hebrew"];
export const LOCATIONS = ["Online","Tel Aviv","Jerusalem","Gush Etsion","Efrat","Neve Daniel","Tekoa","Alon Shvut","Pnei Kedem","Bat Ayin","Elazar","Rosh Tzurim","Netivot","Galil","Herzeliya","Not defined","Eilat","Haifa","Hadera","Other"];
export const PREFS = ["Boker","Afternoon","Erev","Nevermind"];

const pick = (v, list) => (list.includes(v) ? v : "");
const str = (v, n) => (typeof v === "string" ? v.replace(/[\u0000-\u001f]/g, " ").trim().slice(0, n) : "");

export function cleanLead(l) {
  l = l && typeof l === "object" ? l : {};
  return {
    first_name: str(l.first_name, 40),
    last_name: str(l.last_name, 80),
    email: str(l.email, 80).toLowerCase(),
    phone: str(l.phone, 30),
    program: pick(l.program, PROGRAMS),
    spoken_language: pick(l.spoken_language, SPOKEN),
    training_language: pick(l.training_language, TRAINING),
    location: pick(l.location, LOCATIONS),
    preference: pick(l.preference, PREFS),
    ole_hadash: l.ole_hadash === true,
    year_of_alya: str(l.year_of_alya, 10),
    summary: str(l.summary, 500),
  };
}

export const EMAIL_RE = /^[^\s@<>"]+@[^\s@<>"]+\.[^\s@<>"]{2,}$/;

// Same-origin only: browsers send Origin on POST; refuse other sites.
export function sameOrigin(request) {
  const o = request.headers.get("Origin");
  if (!o) return true;
  try { return new URL(o).host === new URL(request.url).host; } catch { return false; }
}

export function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });
}
