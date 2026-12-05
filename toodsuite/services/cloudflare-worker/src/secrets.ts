// Secrets par marque : convention de nommage, présence, rotation et masquage.
// Les valeurs ne sortent JAMAIS de ce module : seules des booléens et des dates
// (qui ne sont pas des secrets) remontent dans les réponses et les journaux.

import type { Platform } from './types';

/** Secrets requis par plateforme. Le nom réel est `${BASE}__${BRAND_ID_EN_MAJUSCULES}`. */
export const PLATFORM_SECRETS: Partial<Record<Platform, string[]>> = {
  facebook: ['META_PAGE_TOKEN', 'META_PAGE_ID'],
  instagram: ['META_PAGE_TOKEN', 'META_IG_USER_ID'],
  youtube: ['YT_REFRESH_TOKEN', 'YT_CHANNEL_ID'],
};

/** brd_leadlike_fr + META_PAGE_TOKEN → META_PAGE_TOKEN__BRD_LEADLIKE_FR */
export function secretName(base: string, brandId: string): string {
  return `${base}__${brandId.toUpperCase()}`;
}

type SecretEnv = Record<string, unknown>;

function has(env: SecretEnv, name: string): boolean {
  const v = env[name];
  return typeof v === 'string' && v.length > 0;
}

/** Liste des secrets manquants pour publier sur une plateforme pour une marque. */
export function missingSecrets(env: SecretEnv, platform: Platform, brandId: string): string[] {
  return (PLATFORM_SECRETS[platform] ?? []).map((b) => secretName(b, brandId)).filter((n) => !has(env, n));
}

/** Lecture d'une valeur : réservée aux futurs adaptateurs de publication. */
export function readSecret(env: SecretEnv, base: string, brandId: string): string | undefined {
  const v = env[secretName(base, brandId)];
  return typeof v === 'string' && v.length > 0 ? v : undefined;
}

export interface RotationEntry { renewed_on: string; due_on: string }

/**
 * TOKEN_ROTATION (variable non secrète) : JSON { "<NOM_DU_SECRET>": { renewed_on, due_on } }.
 * Les dates ne sont pas sensibles ; elles permettent l'alerte avant expiration.
 */
export function rotationTable(raw: string | undefined): Record<string, RotationEntry> {
  if (!raw) return {};
  try { return JSON.parse(raw) as Record<string, RotationEntry>; } catch { return {}; }
}

export type RotationState = 'ok' | 'due_soon' | 'expired' | 'unknown';

export function rotationState(entry: RotationEntry | undefined, now: Date, warnDays = 14): RotationState {
  if (!entry?.due_on) return 'unknown';
  const due = new Date(`${entry.due_on}T00:00:00Z`).getTime();
  if (Number.isNaN(due)) return 'unknown';
  if (now.getTime() >= due) return 'expired';
  if (due - now.getTime() <= warnDays * 86_400_000) return 'due_soon';
  return 'ok';
}

/** Date d'échéance à 90 jours, pour remplir TOKEN_ROTATION après une rotation. */
export function nextDue(renewedOn: string, days = 90): string {
  const d = new Date(`${renewedOn}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + days);
  return d.toISOString().slice(0, 10);
}

// Motifs de jetons connus (Meta « EAA… », Google « ya29. » / « 1// », clés « AIza… »,
// jetons Bearer). Appliqué à tout texte qui part dans un journal ou une réponse d'erreur.
const TOKEN_PATTERNS: RegExp[] = [
  /EAA[A-Za-z0-9]{20,}/g,
  /ya29\.[A-Za-z0-9._-]{20,}/g,
  /1\/\/[A-Za-z0-9._-]{20,}/g,
  /AIza[0-9A-Za-z_-]{30,}/g,
  /(access_token|refresh_token|client_secret|api_key)=([^&\s"']+)/gi,
  /Bearer\s+[A-Za-z0-9._~+/=-]{8,}/g,
];

export function redact(text: string): string {
  let out = text;
  for (const re of TOKEN_PATTERNS) {
    out = out.replace(re, (m, k) => (typeof k === 'string' && /=/.test(m) ? `${k}=[MASQUÉ]` : '[MASQUÉ]'));
  }
  return out;
}

/** Vue publique de l'état des connexions d'une marque : jamais de valeur. */
export function connectionReport(env: SecretEnv, brandId: string, platforms: Platform[], rotationRaw: string | undefined, now: Date) {
  const table = rotationTable(rotationRaw);
  return platforms.filter((p) => PLATFORM_SECRETS[p]).map((p) => {
    const names = (PLATFORM_SECRETS[p] ?? []).map((b) => secretName(b, brandId));
    const tokenName = names[0]!;
    return {
      platform: p,
      connected: names.every((n) => has(env, n)),
      missing: names.filter((n) => !has(env, n)),
      token_rotation: { secret: tokenName, state: rotationState(table[tokenName], now), due_on: table[tokenName]?.due_on ?? null },
    };
  });
}
