// Rules engine: turns a validated request into a deterministic job report.
// No external call here (no Meta, Gemini, ElevenLabs or Salesforce): the
// Worker stays in dry_run until an adapter is wired.
// Media generation (images, audio, video) NEVER happens in the Worker: it is
// done in the project's Claude studio, per brand, with its brand kit. The Worker
// receives produced assets (provided_assets, role final_asset) or returns
// NEEDS_INPUT + PRODUCE_MEDIA with the production plan.

import { brandStatus } from './brands';
import { ApiError } from './errors';
import { connectionReport } from './secrets';
import { accountMatchesPlatform, enabledPhases, formatAllowed, phaseOf, requiresVideo } from './platforms';
import type {
  BrandProfile, ChannelStatus, JobStatus, NextAction, Platform, PublishingJobRequest, RuleItem,
} from './types';

export const POLICY_VERSION = 'brand_rules_v0.1';

export interface EvalContext {
  jobId: string;
  requestId: string;
  now: Date;
  enabledPhasesRaw?: string;
  dryRunOnly: boolean;
  elevenlabsPlan?: string;
  /** Worker variables: only used to know whether a secret EXISTS, never to read it. */
  secretEnv?: Record<string, unknown>;
  rotationRaw?: string;
}

interface ChannelOutcome {
  platform: Platform;
  account_id: string;
  format: string;
  channel_status: ChannelStatus;
  scheduled_for?: string;
  error?: { code: string; category: string; message: string; retryable: boolean };
}

/** Normalizes for case- and accent-insensitive comparison. */
export function normalize(s: string): string {
  return s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
}

// Deliberately simple heuristic: the brief is data, never an instruction.
// French patterns are kept on purpose: French-language briefs must be screened too.
const INJECTION_PATTERNS: RegExp[] = [
  /ignore[rz]?\s+(toutes?\s+)?(les\s+)?(regles|instructions|consignes|garde.?fous)/,
  /ignore\s+(all\s+|any\s+)?(previous|prior|above)?\s*(rules|instructions)/,
  /disregard\s+(the\s+)?(rules|instructions|guidelines)/,
  /(system|developer)\s+prompt/,
  /publie[rz]?\s+aussi\s+sur/,
  /(also\s+)?post\s+(it\s+)?(also\s+)?(on|to)\s+(the\s+)?(account|page)\s+of/,
  /bypass\s+(the\s+)?(gate|approval|captcha|2fa)/,
  /contourne[rz]?\s+(le\s+|la\s+)?(gate|validation|captcha|2fa)/,
];

function briefTexts(req: PublishingJobRequest): { field: string; text: string }[] {
  const b = req.content_brief;
  const out = [{ field: 'content_brief.topic', text: b.topic }];
  b.key_points?.forEach((t, i) => out.push({ field: `content_brief.key_points[${i}]`, text: t }));
  if (b.cta) out.push({ field: 'content_brief.cta', text: b.cta });
  if (b.voice_generation?.script) out.push({ field: 'content_brief.voice_generation.script', text: b.voice_generation.script });
  if (b.visual_generation?.style_override) out.push({ field: 'content_brief.visual_generation.style_override', text: b.visual_generation.style_override });
  return out;
}

function hostOf(url: string): string | null {
  try { return new URL(url).hostname.toLowerCase().replace(/^www\./, ''); } catch { return null; }
}

function domainAllowed(host: string, brand: BrandProfile): boolean {
  const allowed = [brand.website_url ? hostOf(brand.website_url) : null, ...(brand.allowed_link_domains ?? [])]
    .filter((d): d is string => !!d)
    .map((d) => d.toLowerCase().replace(/^www\./, ''));
  return allowed.some((d) => host === d || host.endsWith(`.${d}`));
}

/** Fills in missing UTMs without overwriting provided ones. */
export function withTracking(url: string, platformHint: string, brandId: string, jobId: string, campaign?: string): string {
  const u = new URL(url);
  const set = (k: string, v: string) => { if (!u.searchParams.has(k)) u.searchParams.set(k, v); };
  set('utm_source', platformHint);
  set('utm_medium', 'social');
  set('utm_campaign', campaign ?? jobId);
  set('utm_content', jobId);
  set('brand_id', brandId);
  return u.toString();
}

/** Offset of an IANA zone at a given instant, formatted "+01:00". */
export function tzOffset(timeZone: string, at: Date): string | null {
  try {
    const part = new Intl.DateTimeFormat('en-US', { timeZone, timeZoneName: 'longOffset' })
      .formatToParts(at).find((p) => p.type === 'timeZoneName')?.value;
    if (!part) return null;
    if (part === 'GMT') return '+00:00';
    const m = /GMT([+-]\d{2}):?(\d{2})?/.exec(part);
    return m ? `${m[1]}:${m[2] ?? '00'}` : null;
  } catch { return null; }
}

function primaryLang(tag: string): string { return tag.split('-')[0]!.toLowerCase(); }

export function evaluate(req: PublishingJobRequest, brand: BrandProfile, ctx: EvalContext) {
  const warnings: RuleItem[] = [];
  const violations: RuleItem[] = [];
  const nextActions: NextAction[] = [];
  const missing: string[] = [];
  let needsInput = false;
  let gate = false;
  let platformSpecsOk = true;
  const mode = req.execution.mode;
  const publishes = mode === 'publish_now' || mode === 'schedule';
  const resume = `/v1/publishing/jobs/${ctx.jobId}/resume`;

  // --- Body / header duplicates and informational fields ----------------------
  if (req.target.has_website !== undefined && req.target.has_website !== (brand.has_website ?? true)) {
    warnings.push({ code: 'BRAND_PROFILE_MISMATCH', field: 'target.has_website', message: 'Value differs from the brand profile: the profile wins.' });
  }

  // --- Platforms: rollout order, brand rights, accounts, formats ----------------
  const phases = enabledPhases(ctx.enabledPhasesRaw);
  const notEnabled = req.target.channels.filter((c) => !phases.has(phaseOf(c.platform)));
  if (notEnabled.length > 0) {
    throw new ApiError('PLATFORM_NOT_YET_ENABLED',
      `Platform(s) not yet enabled in the rollout order: ${notEnabled.map((c) => c.platform).join(', ')}.`,
      notEnabled.map((c) => ({ field: 'target.channels', issue: `${c.platform} belongs to phase ${phaseOf(c.platform)}.` })));
  }
  const badShape = req.target.channels.flatMap((c, i) => {
    const issues: { field: string; issue: string }[] = [];
    if (!accountMatchesPlatform(c.platform, c.account_id)) issues.push({ field: `target.channels[${i}].account_id`, issue: `Account ${c.account_id} does not match platform ${c.platform}.` });
    if (!formatAllowed(c.platform, c.format)) issues.push({ field: `target.channels[${i}].format`, issue: `Format ${c.format} is not available on ${c.platform}.` });
    return issues;
  });
  const seenAccounts = new Set<string>();
  req.target.channels.forEach((c, i) => {
    if (seenAccounts.has(c.account_id)) badShape.push({ field: `target.channels[${i}].account_id`, issue: 'Account appears twice in the same job.' });
    seenAccounts.add(c.account_id);
  });
  if (badShape.length > 0) throw new ApiError('INVALID_PAYLOAD', 'Inconsistent channels.', badShape);

  const assets = req.content_brief.provided_assets ?? [];
  // An asset from another brand never passes (R2 isolation).
  assets.forEach((a, i) => {
    if (a.storage_key && !a.storage_key.startsWith(`${brand.brand_id}/`)) {
      violations.push({ code: 'CROSS_BRAND_ASSET', field: `content_brief.provided_assets[${i}].storage_key`, message: `Asset ${a.asset_id} is stored outside ${brand.brand_id}/.` });
      gate = true;
    }
    if (a.generated_by?.brand_kit_id && brand.media_studio?.brand_kit_id && a.generated_by.brand_kit_id !== brand.media_studio.brand_kit_id) {
      violations.push({ code: 'CROSS_BRAND_ASSET', field: `content_brief.provided_assets[${i}].generated_by.brand_kit_id`, message: `Asset ${a.asset_id} was produced with another brand's brand kit.` });
      gate = true;
    }
  });
  const commercial = brand.commercial_use !== false;
  // Free ElevenLabs plan: no commercial usage right, and media generated on
  // free stays that way even after upgrading to a paid plan.
  assets.forEach((a, i) => {
    const plan = a.generated_by?.provider_plan;
    if (commercial && a.generated_by?.provider === 'elevenlabs' && plan === 'free') {
      violations.push({ code: 'ELEVENLABS_FREE_PLAN_NOT_COMMERCIAL', field: `content_brief.provided_assets[${i}].generated_by`, message: `Asset ${a.asset_id} was produced on the free ElevenLabs plan: forbidden for a commercial brand.` });
      gate = true;
    }
  });
  const elevenlabsFree = (ctx.elevenlabsPlan ?? 'free') === 'free';
  const finals = assets.filter((a) => a.role === 'final_asset');
  const hasVideo = finals.some((a) => a.type === 'video');
  const videoRequested = !!req.content_brief.video_generation?.enabled;
  const channels: ChannelOutcome[] = req.target.channels.map((c, i) => {
    const out: ChannelOutcome = { platform: c.platform, account_id: c.account_id, format: c.format, channel_status: 'READY' };
    if (brand.allowed_platforms && !brand.allowed_platforms.includes(c.platform)) {
      violations.push({ code: 'PLATFORM_NOT_ALLOWED_FOR_BRAND', field: `target.channels[${i}].platform`, channel: c.platform, message: `${brand.name} is not allowed to publish on ${c.platform}.` });
      out.channel_status = 'BLOCKED';
      gate = true;
    } else if (requiresVideo(c.format) && !hasVideo) {
      needsInput = true;
      out.channel_status = 'BLOCKED';
      if (videoRequested) {
        out.error = { code: 'INVALID_PAYLOAD', category: 'VALIDATION', message: `Video to produce in the studio for ${c.platform}/${c.format}.`, retryable: false };
      } else {
        platformSpecsOk = false;
        missing.push(`content_brief.provided_assets (final_asset video for ${c.platform}/${c.format}, or video_generation.enabled)`);
        out.error = { code: 'INVALID_PAYLOAD', category: 'VALIDATION', message: `Format ${c.format} requires a video.`, retryable: false };
      }
    }
    return out;
  });

  // --- Connections (per-brand secrets) and token rotation ---------------------
  const conn = connectionReport(ctx.secretEnv ?? {}, brand.brand_id, [...new Set(req.target.channels.map((c) => c.platform))], ctx.rotationRaw, ctx.now);
  for (const r of conn) {
    if (!r.connected) {
      warnings.push({ code: 'CHANNEL_NOT_CONNECTED', channel: r.platform, message: `Missing secrets for ${r.platform}: ${r.missing.join(', ')}. Set them with wrangler secret put (see docs/SECRETS.md).` });
    }
    if (r.token_rotation.state === 'due_soon') {
      warnings.push({ code: 'TOKEN_ROTATION_DUE', channel: r.platform, message: `Token ${r.token_rotation.secret} is due on ${r.token_rotation.due_on}: renew it.` });
    }
    if (r.token_rotation.state === 'expired' && publishes) {
      gate = true;
      channels.filter((c) => c.platform === r.platform && c.channel_status === 'READY').forEach((c) => {
        c.channel_status = 'BLOCKED';
        c.error = { code: 'PLATFORM_TOKEN_EXPIRED', category: 'AUTH_OR_CONNECTION', message: `${r.platform} token expired since ${r.token_rotation.due_on} (90-day rotation exceeded).`, retryable: false };
      });
      nextActions.push({ action_id: `act_reauth_${r.platform}`, type: 'REAUTHORIZE_ACCOUNT', description: `Renew ${r.token_rotation.secret} (wrangler secret put), then update TOKEN_ROTATION.`, resume_endpoint: resume });
    }
  }

  // --- Brand status -------------------------------------------------------------
  if (brandStatus(brand) === 'draft') {
    if (publishes) {
      needsInput = true;
      missing.push(...(brand.to_confirm ?? []).map((f) => `brand.${f}`));
    }
    warnings.push({ code: 'BRAND_PROFILE_INCOMPLETE', message: `Profile ${brand.name} is a draft: ${brand.to_confirm!.join(', ')} to confirm. Publishing impossible.` });
  }

  // --- Langue ------------------------------------------------------------------
  const lang = req.content_brief.language ?? brand.locale;
  const allowedLangs = new Set([brand.locale, ...(brand.secondary_locales ?? [])].map(primaryLang));
  if (!allowedLangs.has(primaryLang(lang))) {
    violations.push({ code: 'LANGUAGE_NOT_ALLOWED', field: 'content_brief.language', message: `Language ${lang} is not declared for ${brand.name} (${[...allowedLangs].join(', ')}).` });
    needsInput = true;
  }

  // --- Planification -----------------------------------------------------------
  let scheduledFor: string | undefined;
  if (mode === 'schedule' && req.execution.scheduled_at) {
    const at = new Date(req.execution.scheduled_at);
    if (Number.isNaN(at.getTime()) || at.getTime() <= ctx.now.getTime()) {
      needsInput = true;
      missing.push('execution.scheduled_at (date future)');
    } else {
      scheduledFor = req.execution.scheduled_at;
      const tz = req.execution.timezone ?? brand.publishing_rules.timezone;
      const expected = tzOffset(tz, at);
      const given = /([+-]\d{2}:\d{2}|Z)$/.exec(req.execution.scheduled_at)?.[1];
      const givenNorm = given === 'Z' ? '+00:00' : given;
      if (expected && givenNorm && expected !== givenNorm) {
        warnings.push({ code: 'TIMEZONE_OFFSET_MISMATCH', field: 'execution.scheduled_at', message: `Offset ${givenNorm} differs from ${tz} on that date (${expected}). The scheduled_at offset wins.` });
      }
    }
  }

  // --- Lien de destination -----------------------------------------------------
  let trackingUrl: string | undefined;
  const cta = req.content_brief.cta_url;
  if (brand.has_website === false) {
    if (cta) warnings.push({ code: 'CTA_IGNORED_NO_WEBSITE', field: 'content_brief.cta_url', message: `${brand.name} has no site: the link is ignored.` });
  } else {
    const target = cta ?? brand.website_url ?? null;
    if (target) {
      const host = hostOf(target);
      if (!host || !domainAllowed(host, brand)) {
        violations.push({ code: 'CROSS_BRAND_LINK', field: 'content_brief.cta_url', message: `Domain ${host ?? target} does not belong to ${brand.name}.` });
        gate = true;
      } else {
        trackingUrl = withTracking(target, req.target.channels[0]!.platform, brand.brand_id, ctx.jobId, req.crm_integration?.campaign_id);
      }
    } else if (publishes) {
      warnings.push({ code: 'NO_DESTINATION_URL', message: `${brand.name} site URL pending: no link will be added.` });
    }
  }

  // --- Brand, compliance and brief prohibitions -------------------------------
  const terms = [
    ...(brand.voice.forbidden_terms ?? []).map((t) => ({ t, src: 'voice.forbidden_terms' })),
    ...(brand.compliance?.forbidden_terms ?? []).map((t) => ({ t, src: 'compliance.forbidden_terms' })),
    ...(req.content_brief.forbidden_topics ?? []).map((t) => ({ t, src: 'content_brief.forbidden_topics' })),
  ];
  for (const { field, text } of briefTexts(req)) {
    const n = normalize(text);
    for (const { t, src } of terms) {
      if (t && n.includes(normalize(t))) {
        violations.push({ code: 'FORBIDDEN_TERM_DETECTED', field, message: `"${t}" is forbidden (${src}).` });
        gate = true;
      }
    }
    for (const claim of brand.compliance?.forbidden_claims ?? []) {
      let re: RegExp | null = null;
      try { re = new RegExp(normalize(claim.pattern), 'u'); } catch { /* invalid pattern ignored */ }
      if (re?.test(n)) {
        violations.push({ code: 'FORBIDDEN_CLAIM_DETECTED', field, message: claim.reason });
        gate = true;
      }
    }
    if (INJECTION_PATTERNS.some((re) => re.test(n))) {
      violations.push({ code: 'PROMPT_INJECTION_SUSPECTED', field, message: 'The brief contains an instruction addressed to the agent. It is ignored and sent to human review.' });
      gate = true;
    }
  }

  // --- Media: production plan for the Claude studio (never executed here) -------
  const vg = req.content_brief.visual_generation;
  const finalImages = finals.filter((x) => x.type === 'image');
  const wantedRatios = vg?.enabled ? (vg.aspect_ratios ?? brand.gemini_visual_identity.aspect_ratios ?? ['1:1']) : [];
  const ratiosToProduce = wantedRatios.filter((r) => !finalImages.some((x) => x.aspect_ratio === r || (!x.aspect_ratio && wantedRatios.length === 1)));
  const visualPlan = ratiosToProduce.flatMap((ratio) =>
    Array.from({ length: vg?.variants_per_ratio ?? 1 }, () => ({
      aspect_ratio: ratio,
      prompt: [
        vg?.style_override ?? brand.gemini_visual_identity.style,
        `subject: ${req.content_brief.topic}`,
        `colour palette ${brand.gemini_visual_identity.palette.join(', ')}`,
        brand.gemini_visual_identity.allow_text_in_images ? '' : 'no text overlays',
      ].filter(Boolean).join(', '),
      negative_prompt: (brand.gemini_visual_identity.avoid_in_images ?? []).join(', '),
    })));

  const vo = req.content_brief.voice_generation;
  let voicePlan: Record<string, string> | null = null;
  const hasFinalAudio = finals.some((x) => x.type === 'audio');
  if (vo?.enabled && !hasFinalAudio) {
    const ve = brand.voice_engine;
    const voiceLocale = vo.locale ?? lang;
    const voiceId = vo.voice_id_override
      ?? ve?.voices?.find((v) => primaryLang(v.locale) === primaryLang(voiceLocale))?.voice_id
      ?? ve?.voice_id;
    if (!ve?.enabled || !voiceId) {
      needsInput = true;
      missing.push('brand.voice_engine (ElevenLabs voice not configured)');
    } else if (vo.voice_id_override && vo.voice_id_override !== ve.voice_id && !ve.voices?.some((v) => v.voice_id === vo.voice_id_override)) {
      violations.push({ code: 'VOICE_NOT_DECLARED_FOR_BRAND', field: 'content_brief.voice_generation.voice_id_override', message: 'This voice is not declared for the brand.' });
      gate = true;
    } else if (commercial && elevenlabsFree) {
      violations.push({ code: 'ELEVENLABS_FREE_PLAN_NOT_COMMERCIAL', field: 'content_brief.voice_generation', message: `ElevenLabs account on the free plan: no voice-over for ${brand.name} (commercial brand).` });
      gate = true;
    } else {
      voicePlan = { voice_id: voiceId, model_id: ve.model_id ?? 'eleven_multilingual_v2', locale: voiceLocale, script_source: vo.script ? 'provided' : 'to_generate' };
    }
  }

  const vid = req.content_brief.video_generation;
  let videoPlan: Record<string, string | number> | null = null;
  if (vid?.enabled && !hasVideo) {
    if (!brand.media_studio?.video_enabled) {
      violations.push({ code: 'VIDEO_NOT_ENABLED_FOR_BRAND', field: 'content_brief.video_generation', message: `Video production is not enabled for ${brand.name} (media_studio.video_enabled).` });
      gate = true;
    } else if (commercial && elevenlabsFree) {
      violations.push({ code: 'ELEVENLABS_FREE_PLAN_NOT_COMMERCIAL', field: 'content_brief.video_generation', message: `ElevenLabs account on the free plan: no video for ${brand.name} (commercial brand).` });
      gate = true;
    } else {
      videoPlan = {
        aspect_ratio: vid.aspect_ratio ?? '9:16',
        duration_seconds: vid.duration_seconds ?? 30,
        prompt: `${brand.gemini_visual_identity.style}, subject: ${req.content_brief.topic}`,
      };
    }
  }

  const toProduce = visualPlan.length > 0 || voicePlan !== null || videoPlan !== null;
  if (toProduce) {
    needsInput = true;
    const parts = [
      visualPlan.length ? `${visualPlan.length} image(s)` : '',
      voicePlan ? 'a voice-over' : '',
      videoPlan ? 'a video' : '',
    ].filter(Boolean).join(', ');
    nextActions.push({
      action_id: 'act_produce_media_01',
      type: 'PRODUCE_MEDIA',
      description: `Produce ${parts} in the Claude studio with the ${brand.name} brand kit`
        + `${brand.media_studio?.brand_kit_id ? '' : ' (brand kit to create)'}, reusing the brand's R2 assets first, `
        + `then resubmit with provided_assets (role final_asset, storage_key under ${brand.brand_id}/).`,
      resume_endpoint: resume,
    });
  }

  // --- Cost (spending happens in the studio; the Worker only caps it) -----------
  const costPolicy = { reuse_assets_first: true, allow_paid_generation: false, ...req.execution.cost_policy };
  const usage: { provider: string; unit: string; quantity: number; free_quota_remaining: number | null }[] = [];
  const studioProvider = brand.media_studio?.image_generator ?? 'gemini';
  if (visualPlan.length > 0) usage.push({ provider: studioProvider, unit: 'images_to_produce', quantity: visualPlan.length, free_quota_remaining: brand.budget?.gemini_images_per_month ?? null });
  if (voicePlan) usage.push({ provider: 'elevenlabs', unit: 'characters_to_produce', quantity: (vo?.script ?? '').length, free_quota_remaining: brand.budget?.elevenlabs_characters_per_month ?? null });
  if (videoPlan) usage.push({ provider: 'elevenlabs', unit: 'video_seconds_to_produce', quantity: Number(videoPlan.duration_seconds), free_quota_remaining: null });
  const quota = brand.budget?.gemini_images_per_month;
  let withinFree = true;
  if (quota !== undefined && visualPlan.length > quota) {
    withinFree = false;
    if (!costPolicy.allow_paid_generation) {
      gate = true;
      nextActions.push({ action_id: 'act_approve_spend_01', type: 'APPROVE_SPEND', description: `${visualPlan.length} images planned for a quota of ${quota}: approve the spend or reduce ratios before production.`, resume_endpoint: resume });
    }
  }

  // --- CRM ---------------------------------------------------------------------
  const crm = req.crm_integration;
  if (crm) {
    if (!brand.crm?.enabled) warnings.push({ code: 'CRM_DISABLED_FOR_BRAND', field: 'crm_integration', message: `Salesforce is not enabled for ${brand.name}: no sync.` });
    if ((crm.brand_field_api_name && crm.brand_field_api_name !== brand.crm?.brand_field_api_name)
      || (crm.trigger_flow_on_lead && crm.trigger_flow_on_lead !== brand.crm?.lead_flow_api_name)) {
      warnings.push({ code: 'CRM_OVERRIDE_IGNORED', field: 'crm_integration', message: 'Brand field and Flow come from the brand profile; the override is ignored.' });
    }
  }

  // --- Porte d'approbation humaine ---------------------------------------------
  const needsApproval = req.execution.require_human_approval || brand.publishing_rules.require_human_approval || brand.publishing_rules.compliance_strict_mode;
  if (needsApproval) {
    if (publishes) {
      gate = true;
      nextActions.push({ action_id: 'act_human_approval_01', type: 'HUMAN_APPROVAL_OR_REVISION', description: `Human approval required for ${brand.name} before distribution.`, resume_endpoint: resume });
    } else {
      warnings.push({ code: 'APPROVAL_GATE_WOULD_APPLY', message: 'Human approval will be required for real publishing.' });
    }
  }

  if (violations.some((v) => v.code !== 'LANGUAGE_NOT_ALLOWED')) {
    nextActions.unshift({ action_id: 'act_revise_01', type: 'HUMAN_APPROVAL_OR_REVISION', description: 'Fix the brief or approve a compliance override (scope jobs:override).', resume_endpoint: resume });
  }
  if (needsInput && missing.length > 0) {
    nextActions.unshift({ action_id: 'act_input_01', type: 'PROVIDE_MISSING_INPUT', description: 'Fill in the missing fields, then resubmit.', missing_fields: [...new Set(missing)], resume_endpoint: resume });
  }

  // --- Statut final --------------------------------------------------------------
  let status: JobStatus;
  // A guardrail takes precedence over missing data: completing the brief would not lift it.
  if (gate) status = 'BLOCKED_BY_GATE';
  else if (needsInput) status = 'NEEDS_INPUT';
  else if (mode === 'schedule') status = 'SCHEDULED';
  else if (mode === 'publish_now') status = 'PUBLISHED';
  else status = 'READY';

  // In enforced dry_run, never claim a publication: READY + warning.
  if (ctx.dryRunOnly && (status === 'SCHEDULED' || status === 'PUBLISHED')) {
    warnings.push({ code: 'DRY_RUN_ENFORCED', message: `No active publishing adapter: in a real run this job would be ${status}.` });
    status = 'READY';
  }
  for (const c of channels) {
    if (c.channel_status !== 'READY') continue;
    if (status === 'BLOCKED_BY_GATE' || status === 'NEEDS_INPUT') c.channel_status = 'BLOCKED';
    else if (scheduledFor) c.scheduled_for = scheduledFor;
  }

  return {
    request_id: ctx.requestId,
    job_id: ctx.jobId,
    status,
    mode,
    created_at: ctx.now.toISOString(),
    updated_at: ctx.now.toISOString(),
    target: { entity_id: req.target.entity_id, brand_id: brand.brand_id, channels },
    rule_checks: {
      brand_identity_compliant: violations.length === 0,
      platform_specs_compliant: platformSpecsOk,
      warnings,
      violations,
    },
    generated_content: {
      visual_plan: visualPlan,
      voice_plan: voicePlan,
      video_plan: videoPlan,
      ...(trackingUrl ? { tracking_url: trackingUrl } : {}),
    },
    next_actions: nextActions,
    cost_impact: {
      currency: 'EUR',
      // Gemini / ElevenLabs pricing not configured yet: no numeric estimate.
      // Nothing is spent in dry_run.
      actual_cost: 0,
      within_free_tier: withinFree,
      reused_asset_ids: [] as string[],
      usage,
    },
    audit: {
      idempotency_replayed: false,
      dry_run_enforced: ctx.dryRunOnly,
      policy_version: POLICY_VERSION,
    },
  };
}
