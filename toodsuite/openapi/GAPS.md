# ToodSuite API v0.1: gaps, inconsistencies and decisions

This document accompanies `openapi.yaml`. Everything marked **[ASSUMPTION]** in the spec is summarized here, pending validation.

## Folder contents

| File | Role |
| --- | --- |
| `openapi.yaml` | Full OpenAPI 3.1 spec (validated with `openapi-spec-validator`) |
| `schemas/brand-profile.schema.json` | Standalone JSON Schema of the brand profile (for CI on `brands/*.json`) |
| `schemas/publishing-job.schema.json` | Standalone JSON Schema of the `POST /publishing/jobs` request |
| `brands/*.json` | The 7 brand profiles, validated against the schema |

Automated checks passed: the 6 examples (scheduling, publish_now with and without a site, scheduled response, blocked response, 7 brands) are valid. Three rules are rejected by the schema alone: `schedule` without `scheduled_at`, `allow_automated_email_verification: true`, and `compliance_strict_mode` without human approval.

## 1. Inconsistencies in the original contract

1. **Duplicate idempotency.** `Idempotency-Key` (header) and `idempotency_key` (body). Decision: the header wins. The body field is deprecated and must equal the header, otherwise `400`. Same for `request_id` and `X-Request-Id`.
2. **Key format.** The header requires a UUID v4, but the example uses `idem_20261205_004812`. Decision: opaque string of 8 to 255 characters, UUID v4 recommended.
3. **No read endpoint.** With a `202` response, a caller without `callback_url` can never learn the result. Added: `GET /publishing/jobs/{job_id}` and `GET /publishing/jobs`.
4. **`200` or `202`?** Not specified. Decision: `202` for asynchronous processing, `200` for `dry_run` and for an idempotent replay (header `Idempotent-Replayed: true`).
5. **Statuses.** `PARTIAL_SUCCESS` and `FAILED` were missing from the project list. An "in progress" status for a `202` response was also missing. Added: `QUEUED`, `PROCESSING`, `CANCELLED`.
6. **Two different `401`s.** A `401` can come from the API (caller token) or from Meta (`PLATFORM_TOKEN_EXPIRED`). A generic HTTP client will think its own token is invalid. Proposal: `UNAUTHENTICATED` as `401`, and `PLATFORM_TOKEN_EXPIRED` as `409` or `424`. **Architect's decision: keep `401`.** To tell the two apart, read `error.code` and `error.category` (`AUTH_OR_CONNECTION`).
7. **Timezone.** `scheduled_at` already carries `+01:00` and `timezone` is also provided. Decision: the `scheduled_at` offset wins. A mismatch triggers the `TIMEZONE_OFFSET_MISMATCH` warning.
8. **`require_human_approval: false` in the blocked example.** Not a contradiction (a rule violation still blocks), but it needs documenting. Done.
9. **`by_channel` keyed by platform.** Two Facebook Pages in one job are impossible. Key by `account_id` in v1.1.
10. **Two brand profile shapes.** `gemini_visual_identity` (7-brand example) and `visual_engine` (HalomotPaz example). Decision: keep `gemini_visual_identity` and add `aspect_ratios` to it.
11. **Batch brand creation.** The example sends `{entity_id, brands:[...]}` although `entity_id` is already in the path. Decision: batch accepted (at most 20 brands, atomic); body `entity_id` tolerated if equal to the path.
12. **Relaxed required fields.** The `publish_now` examples have neither `requester` nor `objective`. They became optional: the caller is derived from the token and the language comes from the brand `locale`. The Google Workspace example has no `execution` block, which stays required.
13. **Mixed `account_id`s.** The contract uses numeric IDs (`fb_page_100000000001`), the Workspace example uses slugs (`fb_page_leadlike_fr`). Both are accepted.
14. Typo in the example copy (French): "stockez votre surplus et **lisser**" should be "lissez".

## 2. Security and guardrails (firm decisions)

- **The body `auth` block carries no authorization value.** Identity and scopes come only from the token (Google Workspace OIDC SSO for humans, service token for Salesforce and other services). A body can be forged.
- **`allow_automated_email_verification` is fixed to `false`.** The agent may detect a verification email in the brand's Workspace mailbox and alert an operator. The code is always entered by a human through `verify-email` (audited by `submitted_by`, at most 5 attempts). No 2FA or CAPTCHA solving.
- **`provision` does not create social accounts.** The endpoint attaches an existing Page or IG account through Meta's official OAuth flow, approved by a human.
- **Salesforce routing comes from the brand config**, versioned in Git. A job may provide `campaign_id` and `lead_source`, but cannot change the Flow or the brand field. This prevents sending leads into another brand's pipeline.
- **The R2 prefix is enforced by the server:** `{brand_id}/{job_id}/...`.
- **`compliance_strict_mode` implies `require_human_approval`.** Checked by the schema.
- **Override on `resume`:** requires the `jobs:override` scope, a reason and an identified human. Everything is recorded in the audit.

## 3. Platform constraints to integrate (verify before implementation)

- **Instagram has no native scheduling through the API.** The contract returns an `external_container_id` at scheduling time, three days ahead. But IG media containers expire (24 h per Meta docs, to re-check). Decision: our scheduler (Cloudflare Queues / Cron) creates the container just before publishing time. The field is therefore absent while the channel is `SCHEDULED`.
- **Per-account IG publishing quota over 24 h** (`content_publishing_limit` endpoint). Check before accepting a job.
- **Native Facebook scheduling** (`scheduled_publish_time`): minimum and maximum window imposed by Meta (about 10 minutes to 30 days, to verify). Outside the window: `422 SCHEDULE_OUT_OF_RANGE`, or scheduling by our scheduler.
- **IG ratios:** 4:5 to 1.91:1 for feed, 9:16 for Reels and Stories.
- **Health and pharmacy (Pharmacie Privee):** Meta and Google advertising policies on pharmaceutical products may forbid some content, even organic. They depend on target countries and product type.
- **YouTube** (core channel, phase 1). Points to verify before implementing:
  - A video uploaded through the API from an unaudited Google Cloud project is forced to **private**. The YouTube API compliance audit must pass before any public publishing.
  - The default quota is about 10,000 units per day, and one upload costs about 1,600. That is roughly 6 videos a day for the whole portfolio. One more argument for batch scheduling.
  - A Short is a vertical video of about 3 minutes at most. There is no separate "Short" endpoint.
  - The `short` format makes no sense without a video. For the leadlike.fr post in example A, if no video is provided or reusable, the YouTube channel moves to `NEEDS_INPUT` (no video generation planned in the stack).

Sources: [Instagram Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing/), [IG Container](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-container), [IG Content Publishing Limit](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit), [Pages API Posts](https://developers.facebook.com/docs/pages-api/posts).

## 4. Undefined, to specify

- How `brand_match_score` is computed: model judgment, embeddings or checklist? A per-brand threshold is also needed (`min_brand_match_score`, proposed at 0.85).
- Retry policy: number of attempts, backoff, and link with `allow_auto_retry`.
- Idempotency key retention (proposed: 24 h).
- Webhook signing (proposed: HMAC-SHA256 and `event_id` for deduplication).
- Per-brand scope model and Google Workspace group mapping.
- Events sent back to Salesforce (publication, performance): target objects (`CampaignMember`? a custom `Social_Post__c` object?).

## 5. Open business points (brands stay in `status: draft` until resolved)

- **HalomotPaz:** bedtime stories for children, in French (per `halomot-paz/README.md`). No website (decided). Still to provide: the palette, the real ElevenLabs `voice_id` and the publishing timezone. The existing `halomot-paz/` engine (YouTube, Facebook, Instagram, Telegram, RSS feed) already publishes this brand: ToodSuite does not replace it for now. Convergence comes later (same R2 state, same anti-duplicate guardrails). Telegram is not in the rollout order: to decide.
- **Pharmacie Privee:** target countries, parapharmacy and wellness only or regulated products, mandatory legal notices.
- **jerusalaime:** possible custom domain.
- **leadlike.co.il, metaktech.co.il, webschool.org.il:** art direction and palette (provisional values proposed).

## 6. Cost and architect protection

- **Per-job `CostPolicy`:** `reuse_assets_first` (true by default), `allow_paid_generation` (false by default), `max_job_cost_eur`, `allow_crm_sync`.
- **Per-brand `budget`:** monthly cap in euros (0 by default, so free only), Gemini image and ElevenLabs character quotas, SoundCloud minutes, alert threshold.
- **Expected overrun:** `BLOCKED_BY_GATE` with the `APPROVE_SPEND` action. Never a silent spend.
- **Report:** new `cost_impact` section (estimated and actual cost, `within_free_tier`, reused R2 assets, usage per provider and remaining free quota).
- **Generation:** `visual_generation.enabled` and `voice_generation.enabled` default to `false`. An R2 asset of the same brand is always preferred.
- **Salesforce:** `crm.enabled: false` on jerusalaime and HalomotPaz.
- **Scheduling:** `schedule_strategy: batch` joins the brand's next batch.
- **Tension to resolve:** `publish_now` goes against the "scheduled first" principle. It stays allowed but is subject to the same budget. It could be reserved to a `jobs:publish_now` scope.
- Free-tier figures (10 GB-month R2, 2 h SoundCloud upload) come from the architect's notes and must be verified before becoming thresholds in code.

## 7. Channel rollout order

- The `Platform` enum follows the imposed order: facebook, instagram, youtube, then soundcloud, apple_podcasts and spotify, tiktok, snapchat. The `x-rollout-order` extension makes it machine-readable.
- **Platform not yet enabled:** `422 PLATFORM_NOT_YET_ENABLED` (action `WAIT_FOR_ROLLOUT`). The server refuses to enable a phase before the previous one.
- **Reserved formats:** `audio_track` (SoundCloud), `podcast_episode` (Apple and Spotify via RSS), `short_vertical` (TikTok), `snap_story` and `spotlight` (Snapchat). Their detailed payloads (RSS metadata, GUID, artwork) will be specified when each phase opens.
- **Podcasts:** the "account" is an RSS feed (`podcast_feed_*`). The AI voice notice is carried by `voice_generation.ai_voice_disclosure` (true by default).

## 8. Website and publish_now

- **`has_website` and `website_url` live in the brand profile.** If sent in `target`, they are informational and the profile wins.
- **`cta_url`:** its domain must belong to the brand, otherwise `CROSS_BRAND_LINK`. Missing UTMs are filled in by the server. HalomotPaz: `null`, no link.
- **Site URLs:** https://pharmacieprivee.com and https://jerusalaime.pages.dev, taken from `domain-management` (`sites/`, `docs/domain-state.md`). jerusalaime has no custom domain yet.
- **`publish_now` + `delay_seconds` (0 to 3,600):** gates stay active. Pharmacie Privee always goes through human approval. A brand in `draft` does not publish.

## 9. Direct connections, no intermediary

- **Meta:** the architect's own Meta Developer app, with the Graph API (Pages) and the Instagram API, pinned version (`connection.api_version`). Tokens stored in Cloudflare secrets, never returned by the API.
- **Split of roles:** Meta's official MCP servers (`mcp.facebook.com/devtools`, `mcp.facebook.com/ads`) are for administration, diagnostics and ads, with least-privilege OAuth and read-only by default. Organic publishing goes through a direct Graph / Instagram API adapter in the Worker.
- **Vendor-published official MCP servers:** allowed through `connection.method: official_mcp`. No community wrappers or relay SaaS. The engine does not depend on an MCP server for organic publishing: the reference path stays the direct API. Coverage of Meta's official MCP servers (Ads, developer tools, WhatsApp) must be re-checked at implementation time.
- **Platform quotas:** read at the source (`content_publishing_limit` → `config.quota_total`) and exposed in `Account.publishing_quota`. Never hard-coded, since scoping notes mention 100 and later 50 posts per 24 h. A carousel counts as one post, with at most 20 items. If the quota is exhausted: `PLATFORM_PUBLISHING_QUOTA_EXHAUSTED`, or shift to the next batch. We do not wait for the platform to reject. The Instagram quota applies per account, not to the whole portfolio.
- **Ownership:** `connection.app_owner` must be the architect or their entity, for the Meta app as well as the Google Cloud project.
- **Professional accounts only:** Facebook Page, Instagram Business or Creator. A personal profile is refused at attachment.
- **Prompt injection:** brief, assets and webhooks are treated as data. A hidden instruction triggers `PROMPT_INJECTION_SUSPECTED` and a human gate.

## 10. Discrepancy to resolve with domain-management

`docs/PROJECT.md` (decisions of 3 and 4 December) describes leadlike.fr as a web agency, with informal address and a palette of yellow #ffd23f, coral #ff6b57 and blue #0072bc. The brand profile instead follows the 5 December example: "lead acquisition, ROI", formal address, palette #0F172A / #2563EB. The profile was not changed: the architect decides which one wins.

## 11. Media generation in the Claude studio (architect's decision, 5 December)

- Images, audio and video are produced in the project's Claude studio. Each brand uses its brand kit (`media_studio.brand_kit_id`, ElevenLabs). The Worker holds no Gemini or ElevenLabs key.
- **Flow:** the job requests `visual_generation`, `voice_generation` or `video_generation`. The Worker returns `NEEDS_INPUT` with the `PRODUCE_MEDIA` action and the plan (prompts, ratios, voice, duration). The studio produces the media, reusing the brand's R2 assets first, then stores them under `{brand_id}/`. The job is resubmitted with `provided_assets` (role `final_asset`, `generated_by`).
- **Cost:** the Worker caps (brand budget, `APPROVE_SPEND`), the studio spends. A generation costs ElevenLabs credits: it is never started without an explicit request.
- **Video:** enabled only for HalomotPaz (`media_studio.video_enabled`).
- **To do:** create one ElevenLabs brand kit per brand (palette, style, logo). `brand_kit_id` values are `null` meanwhile.

## 12. Free tiers and ElevenLabs plan (architect's scoping, 5 December)

- **ElevenLabs plan checked on 5 December: Starter (paid, active).** Commercial use is therefore allowed. The Worker carries `ELEVENLABS_PLAN = "starter"`. If it goes back to `free`, voice and video are blocked for commercial brands (`ELEVENLABS_FREE_PLAN_NOT_COMMERCIAL`). Audio produced on `free` stays refused, even after upgrading (`generated_by.provider_plan`).
- **Images:** Gemini by default (`media_studio.image_generator: gemini`), with a free Google AI Studio key and no billing account linked. A quota overrun gives a 429 error and never a bill. ElevenLabs stays the fallback, on credits.
- **Studio rule before every production:** re-read the plan and ElevenLabs credits (`account_get_usage`), estimate the cost, and move to `BLOCKED_BY_GATE` (`APPROVE_SPEND`) if credits do not cover the production or less than 20% of the monthly quota remains. Any step that requires a card or billing also stops at the gate.
- **Preference order:** reuse a brand R2 asset, otherwise free Gemini, otherwise ElevenLabs.
- **Statuses:** a guardrail now takes precedence over missing data. If both exist, the status is `BLOCKED_BY_GATE`, with every action listed in `next_actions`.
- **Open:** the studio has no access to a Gemini key yet. There is no Gemini connector in the project, and the `webschool-chat` key is a Pages secret that cannot be read back. A location must be chosen.

## 13. Meta secrets and rotation (architect's procedure, 5 December)

- A single Meta Business app, attached to the portfolio that owns the Pages. Test mode while dry_run.
- Secrets named `<BASE>__<BRAND_ID>`, set by the architect with `wrangler secret put`, never in Git. Guide: `toodsuite/docs/SECRETS.md`.
- `GET /brands/{brand_id}/connections` added: presence and due date, never values.
- 90-day rotation through the non-secret `TOKEN_ROTATION` variable. Alert at 14 days, channel blocked after the due date (`PLATFORM_TOKEN_EXPIRED`).
- Clean `401 UNAUTHENTICATED` for the ToodSuite API; `redact()` on logs and errors.
- Open: move later to a Business Manager system user; pin the Graph API version when the adapters are built; token protection of the existing MCP Workers (outside this repository, architect approval required); check `old-union-8eb4` before deletion.

## 14. Content enrichment: the HalomotPaz case (5 December)

Autonomous pipeline in the HalomotPaz stories repository: story → `scenes.json` (12 scenes) → 1 Gemini image per hour (hourly workflow) → 9:16 edit with no burned-in text → separate FR and EN `.srt` → private YouTube upload + scheduling (Sunday or Wednesday 18:00, Asia/Jerusalem).

- Not yet run against the real services. GitHub secrets to be created by the architect.
- Unaudited Google project: API videos forced to private; a click in Studio may still be needed.
- Following stories not automated.
- Secrets named outside the `<BASE>__<BRAND_ID>` convention: convergence pending a decision.
- This pipeline is the reference for steps 3, 6, 7 and 9 of the ToodSuite enrichment pipeline (video enabled for HalomotPaz only).
