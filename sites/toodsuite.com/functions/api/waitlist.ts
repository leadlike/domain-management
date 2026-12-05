// POST /api/waitlist : inscription à la liste d'attente (derrière WAITLIST_ENABLED).
// GET  /api/waitlist : { enabled } pour que la page ouvre ou non le formulaire.
// N'envoie aucun e-mail, ne transmet rien à un CRM.

interface Env {
  WAITLIST_ENABLED?: string;
  WAITLIST_DB?: D1Database;
}

const ROLES = new Set(['training', 'educator', 'creator', 'multibrand', 'developer', 'other']);
const LOCALES = new Set(['fr', 'en', 'he', 'ar']);
const EMAIL = /^[^\s@<>"']{1,64}@[^\s@<>"']{1,190}\.[A-Za-z]{2,24}$/;
const MIN_FILL_MS = 3_000;
const MAX_FILL_MS = 24 * 3_600_000;

const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' },
  });

const enabled = (env: Env) => env.WAITLIST_ENABLED === 'true' && !!env.WAITLIST_DB;

async function sha256(text: string): Promise<string> {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

type Input = { email?: unknown; role?: unknown; locales?: unknown; message?: unknown; consent?: unknown; website?: unknown; t?: unknown };

async function readInput(request: Request): Promise<Input | null> {
  const type = request.headers.get('Content-Type') ?? '';
  if (type.includes('application/json')) {
    try { return (await request.json()) as Input; } catch { return null; }
  }
  if (type.includes('application/x-www-form-urlencoded') || type.includes('multipart/form-data')) {
    const f = await request.formData();
    return {
      email: f.get('email'), role: f.get('role'), locales: f.getAll('locales'), message: f.get('message') ?? '',
      consent: f.get('consent') === 'yes', website: f.get('website') ?? '', t: Number(f.get('t')),
    };
  }
  return null;
}

export const onRequestGet: PagesFunction<Env> = async ({ env }) => json(200, { enabled: enabled(env) });

export const onRequestPost: PagesFunction<Env> = async ({ request, env }) => {
  if (!enabled(env)) return json(404, { error: 'not_found' });
  if ((Number(request.headers.get('Content-Length')) || 0) > 8_192) return json(413, { error: 'too_large' });

  const input = await readInput(request);
  if (!input) return json(400, { error: 'invalid' });

  // Robots : champ piège rempli ou formulaire envoyé trop vite / trop tard. Réponse neutre, rien n'est écrit.
  const elapsed = Date.now() - Number(input.t);
  if ((typeof input.website === 'string' && input.website.trim() !== '') || !Number.isFinite(elapsed) || elapsed < MIN_FILL_MS || elapsed > MAX_FILL_MS) {
    return json(202, { status: 'accepted' });
  }

  const email = typeof input.email === 'string' ? input.email.trim().toLowerCase() : '';
  const role = typeof input.role === 'string' ? input.role : '';
  const locales = Array.isArray(input.locales) ? [...new Set(input.locales.filter((l): l is string => typeof l === 'string' && LOCALES.has(l)))] : [];
  const message = typeof input.message === 'string' ? input.message.trim().slice(0, 1_000) : '';
  if (!EMAIL.test(email) || email.length > 254 || !ROLES.has(role) || input.consent !== true) return json(400, { error: 'invalid' });

  const now = new Date().toISOString();
  const emailHash = await sha256(email);
  // Une adresse n'est stockée qu'une fois ; un doublon reçoit la même réponse (rien ne révèle s'il existait).
  await env.WAITLIST_DB!.prepare(
    'INSERT OR IGNORE INTO waitlist (id, email_hash, email, role, locales, message, consent_at, created_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?7)',
  ).bind(crypto.randomUUID(), emailHash, email, role, JSON.stringify(locales), message, now).run();

  return json(202, { status: 'accepted' });
};

export const onRequest: PagesFunction<Env> = async () => json(405, { error: 'method_not_allowed' });
