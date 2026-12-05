// Types minimaux alignés sur openapi/social-engine.openapi.yaml.
// La validation de forme est faite par JSON Schema (src/validation.ts) ; ces types
// ne servent qu'au moteur de règles.

export type Platform =
  | 'facebook' | 'instagram' | 'youtube' | 'soundcloud'
  | 'apple_podcasts' | 'spotify' | 'tiktok' | 'snapchat';

export type JobStatus =
  | 'QUEUED' | 'PROCESSING' | 'READY' | 'SCHEDULED' | 'PUBLISHED'
  | 'NEEDS_INPUT' | 'BLOCKED_BY_GATE' | 'PARTIAL_SUCCESS' | 'FAILED' | 'CANCELLED';

export type ChannelStatus =
  | 'PENDING' | 'READY' | 'SCHEDULED' | 'PUBLISHED' | 'BLOCKED' | 'FAILED' | 'CANCELLED' | 'SKIPPED';

export type Mode = 'publish_now' | 'schedule' | 'draft' | 'dry_run';

export interface ChannelRequest { platform: Platform; account_id: string; format: string }

export interface ProvidedAsset {
  asset_id: string; type: 'image' | 'video' | 'audio'; url: string; role: string;
  aspect_ratio?: string; duration_seconds?: number; storage_key?: string;
  generated_by?: { studio?: string; provider?: string; brand_kit_id?: string; generation_id?: string; provider_plan?: string };
}

export interface PublishingJobRequest {
  request_id?: string;
  idempotency_key?: string;
  requester?: { caller_id: string; caller_type: string; callback_url?: string };
  target: {
    entity_id: string; brand_id: string; channels: ChannelRequest[];
    has_website?: boolean; website_url?: string | null;
  };
  execution: {
    mode: Mode; scheduled_at?: string; timezone?: string; delay_seconds?: number;
    require_human_approval?: boolean; allow_auto_retry?: boolean;
    schedule_strategy?: 'exact' | 'next_brand_window' | 'batch';
    cost_policy?: { reuse_assets_first?: boolean; allow_paid_generation?: boolean; max_job_cost_eur?: number; allow_crm_sync?: boolean };
  };
  content_brief: {
    objective?: string; topic: string; key_points?: string[]; cta?: string; cta_url?: string | null;
    language?: string; forbidden_topics?: string[]; provided_assets?: ProvidedAsset[];
    visual_generation?: { enabled: boolean; aspect_ratios?: string[]; variants_per_ratio?: number; style_override?: string | null };
    voice_generation?: { enabled: boolean; script?: string | null; locale?: string; voice_id_override?: string | null };
    video_generation?: { enabled: boolean; aspect_ratio?: string; duration_seconds?: number; with_voiceover?: boolean };
  };
  crm_integration?: { provider: 'salesforce'; sync_leads?: boolean; campaign_id?: string; lead_source?: string; brand_field_api_name?: string; trigger_flow_on_lead?: string };
  email_and_account_policy?: Record<string, unknown>;
  auth?: { actor_email?: string; scopes?: string[] };
}

export interface BrandProfile {
  brand_id: string; name: string; entity_id?: string;
  has_website?: boolean; website_url?: string | null; allowed_link_domains?: string[];
  locale: string; secondary_locales?: string[];
  voice: { tone: string[]; forbidden_terms?: string[]; max_hashtags?: number };
  gemini_visual_identity: { style: string; palette: string[]; avoid_in_images?: string[]; aspect_ratios?: string[]; allow_text_in_images?: boolean };
  publishing_rules: { timezone: string; require_human_approval?: boolean; compliance_strict_mode?: boolean };
  compliance?: { forbidden_terms?: string[]; forbidden_claims?: { pattern: string; reason: string }[] };
  voice_engine?: { provider: 'elevenlabs'; enabled: boolean; voice_id?: string; model_id?: string; voices?: { locale: string; voice_id: string }[] };
  crm?: { enabled?: boolean; brand_field_api_name?: string; lead_flow_api_name?: string };
  media_studio?: { provider?: 'claude_project'; brand_kit_id?: string | null; image_generator?: string; video_enabled?: boolean };
  budget?: { gemini_images_per_month?: number; elevenlabs_characters_per_month?: number };
  allowed_platforms?: Platform[];
  to_confirm?: string[];
  commercial_use?: boolean;
}

export interface RuleItem { code: string; message: string; field?: string; channel?: Platform }

export interface NextAction {
  action_id: string; type: string; description: string;
  missing_fields?: string[]; resume_endpoint?: string;
}

export interface Caller { caller_id: string; brands: string[]; scopes: string[] }

export interface Env {
  API_TOKENS?: string;
  ENABLED_PHASES?: string;
  DRY_RUN_ONLY?: string;
  /** Plan ElevenLabs du compte (free, starter, creator...). Vérifié par le studio avant chaque production. */
  ELEVENLABS_PLAN?: string;
  /** JSON non secret : { "<NOM_DU_SECRET>": { renewed_on, due_on } } (rotation à 90 jours). */
  TOKEN_ROTATION?: string;
  /** Secrets par marque, ex. META_PAGE_TOKEN__BRD_LEADLIKE_FR (jamais dans Git). */
  [secret: string]: string | undefined;
}
