// Point d'entrée du Worker : routage, authentification, isolation par marque,
// validation de schéma, puis moteur de règles en dry_run.

import { BRANDS, ENTITIES, brandStatus, entityOf } from './brands';
import { ApiError, errorResponse, json } from './errors';
import { evaluate } from './rules';
import { connectionReport, redact } from './secrets';
import type { Caller, Env, PublishingJobRequest } from './types';
import { validateJobRequest } from './validation';

const ULID_ALPHABET = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';

export function ulid(now = Date.now()): string {
  let t = now;
  let time = '';
  for (let i = 0; i < 10; i++) { time = ULID_ALPHABET[t % 32] + time; t = Math.floor(t / 32); }
  const rnd = crypto.getRandomValues(new Uint8Array(16));
  let rand = '';
  for (let i = 0; i < 16; i++) rand += ULID_ALPHABET[rnd[i]! % 32];
  return time + rand;
}

function timingSafeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

/** L'identité vient uniquement du jeton, jamais du corps de la requête. */
export function authenticate(req: Request, env: Env): Caller {
  const header = req.headers.get('Authorization') ?? '';
  const m = /^Bearer\s+(.+)$/.exec(header);
  if (!m) throw new ApiError('UNAUTHENTICATED', 'En-tête Authorization: Bearer manquant.');
  let tokens: Record<string, Caller> = {};
  try { tokens = env.API_TOKENS ? JSON.parse(env.API_TOKENS) : {}; } catch {
    throw new ApiError('INTERNAL_ORCHESTRATOR_ERROR', 'Configuration API_TOKENS illisible.');
  }
  for (const [tok, caller] of Object.entries(tokens)) {
    if (timingSafeEqual(tok, m[1]!)) return caller;
  }
  throw new ApiError('UNAUTHENTICATED', 'Jeton inconnu ou révoqué.');
}

function canAccessBrand(caller: Caller, brandId: string): boolean {
  return caller.brands.includes('*') || caller.brands.includes(brandId);
}

function requireScope(caller: Caller, scope: string) {
  if (!caller.scopes.includes(scope)) throw new ApiError('FORBIDDEN_BRAND_SCOPE', `Scope ${scope} requis.`);
}

async function createJob(request: Request, env: Env, caller: Caller, requestId: string): Promise<Response> {
  requireScope(caller, 'publishing:write');
  const idem = request.headers.get('Idempotency-Key');
  if (!idem || idem.length < 8 || idem.length > 255) {
    throw new ApiError('INVALID_PAYLOAD', 'En-tête Idempotency-Key obligatoire (8 à 255 caractères).', [{ field: 'Idempotency-Key', issue: 'absent ou invalide' }]);
  }
  let body: unknown;
  try { body = await request.json(); } catch {
    throw new ApiError('INVALID_PAYLOAD', 'Corps JSON illisible.');
  }
  const issues = validateJobRequest(body);
  if (issues.length > 0) throw new ApiError('INVALID_PAYLOAD', 'La requête ne respecte pas le schéma publishing-job.', issues);
  const req = body as PublishingJobRequest;

  // Doublons corps / en-têtes : tolérés seulement s'ils concordent.
  if (req.idempotency_key && req.idempotency_key !== idem) {
    throw new ApiError('INVALID_PAYLOAD', 'idempotency_key du corps différent de l\'en-tête Idempotency-Key.', [{ field: 'idempotency_key', issue: 'doit être égal à l\'en-tête' }]);
  }
  if (req.requester && req.requester.caller_id !== caller.caller_id) {
    throw new ApiError('FORBIDDEN_BRAND_SCOPE', 'requester.caller_id ne correspond pas au jeton.');
  }
  if (req.auth?.scopes && req.auth.scopes.some((s) => !caller.scopes.includes(s))) {
    throw new ApiError('FORBIDDEN_BRAND_SCOPE', 'Le bloc auth du corps revendique des scopes absents du jeton.');
  }

  const brand = BRANDS.get(req.target.brand_id);
  if (!brand || entityOf(brand.brand_id) !== req.target.entity_id) {
    throw new ApiError('ENTITY_OR_BRAND_NOT_FOUND', `Marque ${req.target.brand_id} introuvable dans l'entité ${req.target.entity_id}.`);
  }
  if (!canAccessBrand(caller, brand.brand_id)) {
    throw new ApiError('FORBIDDEN_BRAND_SCOPE', `Le jeton n'a pas accès à ${brand.brand_id}.`);
  }

  const now = new Date();
  const report = evaluate(req, brand, {
    jobId: `job_${ulid(now.getTime())}`,
    requestId,
    now,
    enabledPhasesRaw: env.ENABLED_PHASES,
    dryRunOnly: env.DRY_RUN_ONLY !== 'false',
    elevenlabsPlan: env.ELEVENLABS_PLAN,
    secretEnv: env,
    rotationRaw: env.TOKEN_ROTATION,
  });
  return json(report, 200, { 'X-Request-Id': requestId, 'X-Dry-Run': String(report.audit.dry_run_enforced) });
}

export async function handle(request: Request, env: Env): Promise<Response> {
  const requestId = request.headers.get('X-Request-Id')?.slice(0, 128) || `req_${crypto.randomUUID()}`;
  try {
    const url = new URL(request.url);
    const path = url.pathname.replace(/\/+$/, '');
    const method = request.method;

    if (method === 'GET' && path === '/v1/health') {
      return json({ status: 'ok', dry_run_only: env.DRY_RUN_ONLY !== 'false', enabled_phases: env.ENABLED_PHASES ?? '1' }, 200, { 'X-Request-Id': requestId });
    }

    const caller = authenticate(request, env);

    if (method === 'POST' && path === '/v1/publishing/jobs') return await createJob(request, env, caller, requestId);

    let m = /^\/v1\/brands\/([a-z0-9_]+)$/.exec(path);
    if (method === 'GET' && m) {
      requireScope(caller, 'brands:read');
      const brand = BRANDS.get(m[1]!);
      if (!brand || !canAccessBrand(caller, brand.brand_id)) throw new ApiError('ENTITY_OR_BRAND_NOT_FOUND', `Marque ${m[1]} introuvable.`);
      return json({ ...brand, entity_id: entityOf(brand.brand_id), status: brandStatus(brand), policy_version: 'brand_rules_v0.1' }, 200, { 'X-Request-Id': requestId });
    }

    m = /^\/v1\/brands\/([a-z0-9_]+)\/connections$/.exec(path);
    if (method === 'GET' && m) {
      requireScope(caller, 'brands:read');
      const brand = BRANDS.get(m[1]!);
      if (!brand || !canAccessBrand(caller, brand.brand_id)) throw new ApiError('ENTITY_OR_BRAND_NOT_FOUND', `Marque ${m[1]} introuvable.`);
      // Présence et échéances uniquement : aucune valeur de secret n'est renvoyée.
      const data = connectionReport(env, brand.brand_id, brand.allowed_platforms ?? [], env.TOKEN_ROTATION, new Date());
      return json({ brand_id: brand.brand_id, data }, 200, { 'X-Request-Id': requestId });
    }

    m = /^\/v1\/entities\/([a-z0-9_]+)\/brands$/.exec(path);
    if (method === 'GET' && m) {
      requireScope(caller, 'brands:read');
      const ids = ENTITIES[m[1]!];
      if (!ids) throw new ApiError('ENTITY_OR_BRAND_NOT_FOUND', `Entité ${m[1]} introuvable.`);
      const data = ids.filter((id) => canAccessBrand(caller, id)).map((id) => {
        const b = BRANDS.get(id)!;
        return { brand_id: id, name: b.name, locale: b.locale, status: brandStatus(b), to_confirm: b.to_confirm ?? [] };
      });
      return json({ data }, 200, { 'X-Request-Id': requestId });
    }

    if (path.startsWith('/v1/')) {
      throw new ApiError('NOT_IMPLEMENTED', `${method} ${path} est spécifié dans l'OpenAPI mais pas encore implémenté (v0.1 = dry_run).`);
    }
    return json({ error: { code: 'NOT_FOUND', message: 'Route inconnue.' } }, 404);
  } catch (e) {
    if (e instanceof ApiError) return errorResponse(e, requestId);
    console.error('erreur interne', redact(e instanceof Error ? `${e.message}\n${e.stack ?? ''}` : String(e)));
    return errorResponse(new ApiError('INTERNAL_ORCHESTRATOR_ERROR', 'Erreur interne inattendue.'), requestId);
  }
}

export default { fetch: handle } satisfies ExportedHandler<Env>;
