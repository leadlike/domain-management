import type { Platform } from './types';

// Ordre de déploiement imposé par l'architecte (miroir de x-rollout-order dans la spec).
export const ROLLOUT: { phase: number; platforms: Platform[] }[] = [
  { phase: 1, platforms: ['facebook', 'instagram', 'youtube'] },
  { phase: 2, platforms: ['soundcloud'] },
  { phase: 3, platforms: ['apple_podcasts', 'spotify'] },
  { phase: 4, platforms: ['tiktok'] },
  { phase: 5, platforms: ['snapchat'] },
];

export function phaseOf(p: Platform): number {
  return ROLLOUT.find((r) => r.platforms.includes(p))?.phase ?? Number.POSITIVE_INFINITY;
}

/** Lit ENABLED_PHASES ("1" ou "1,2"). Refuse une phase activée sans la précédente. */
export function enabledPhases(raw: string | undefined): Set<number> {
  const phases = (raw ?? '1').split(',').map((s) => Number(s.trim())).filter((n) => Number.isInteger(n) && n > 0);
  const set = new Set(phases);
  for (const p of set) {
    if (p > 1 && !set.has(p - 1)) {
      throw new Error(`ENABLED_PHASES invalide : la phase ${p} est activée sans la phase ${p - 1}.`);
    }
  }
  return set;
}

const ACCOUNT_PREFIX: Record<Platform, RegExp> = {
  facebook: /^fb_page_/,
  instagram: /^ig_(biz|creator)_/,
  youtube: /^yt_(channel|chan)_/,
  soundcloud: /^sc_user_/,
  apple_podcasts: /^podcast_feed_/,
  spotify: /^podcast_feed_/,
  tiktok: /^tt_user_/,
  snapchat: /^snap_profile_/,
};

export function accountMatchesPlatform(p: Platform, accountId: string): boolean {
  return ACCOUNT_PREFIX[p].test(accountId);
}

const FORMATS: Record<Platform, string[]> = {
  facebook: ['feed_post', 'link_post', 'video_post', 'reel', 'story'],
  instagram: ['single_image', 'carousel', 'carousel_or_single', 'reel', 'story'],
  youtube: ['short', 'youtube_short', 'youtube_video', 'video_or_short'],
  soundcloud: ['audio_track'],
  apple_podcasts: ['podcast_episode'],
  spotify: ['podcast_episode'],
  tiktok: ['short_vertical'],
  snapchat: ['snap_story', 'spotlight'],
};

export function formatAllowed(p: Platform, format: string): boolean {
  return FORMATS[p].includes(format);
}

/** Formats qui ne peuvent pas être publiés sans vidéo (aucune génération vidéo dans la stack). */
const VIDEO_FORMATS = new Set(['video_post', 'reel', 'short', 'youtube_short', 'youtube_video', 'video_or_short', 'short_vertical', 'spotlight']);
export function requiresVideo(format: string): boolean {
  return VIDEO_FORMATS.has(format);
}
