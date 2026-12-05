# ToodSuite — multi-brand publishing engine

## Two ways to use ToodSuite

| Path | For whom | How |
| --- | --- | --- |
| **Download the code** | Developers, integrators | Clone this folder, run the Worker locally with neutral values (`.dev.vars.example`), plug in your own accounts. No live connection is provided. |
| **Sign up for the hosted service** | Brands and teams that do not want to host anything | Sign up on the hosted service site (toodsuite.com). Proprietary logic, private configuration, keys and every paid action stay with the operator. |

### This public repository contains no connection data

- No API key, token, password, private endpoint, account or Page ID, nor real Flow name.
- IDs in examples (`fb_page_100000000001`, `Example_Lead_Routing_Flow`…) are fictitious.
- Real configuration (tokens, sender addresses, `brand_kit_id`, account IDs) lives in Cloudflare secrets or private storage, never in Git.
- Any contribution that adds connection data is rejected.

License: [GNU AGPL-3.0](LICENSE). Publisher: Metaktech Ltd. (Israel).

API engine that receives content requests, applies each brand's identity and guardrails, then schedules or publishes to the brands' pages.

**Split of roles:**
- **Generation** of images, audio and video happens in the ToodSuite project's **Claude studio**, per brand, with the brand kit (free Gemini through Google AI Studio first for images; ElevenLabs connector for voice, video and as fallback).
- The **Worker** holds no generation key. It receives produced assets (`provided_assets`, role `final_asset`, stored under `{brand_id}/` in R2). When some are missing it returns `NEEDS_INPUT` with the `PRODUCE_MEDIA` action and the production plan.

> **v0.1 status: dry_run only.** The Worker validates, checks and produces the full report (status, rules, media production plan for the studio, tracked link, cost), but **publishes nothing**. No Meta / YouTube adapter is wired and no platform token is configured. Every response carries `audit.dry_run_enforced: true` and the `X-Dry-Run: true` header.

## Contents

| Folder | Role |
| --- | --- |
| `openapi/social-engine.openapi.yaml` | API contract (OpenAPI 3.1). `openapi/GAPS.md` lists decisions and open points. |
| `brands/*.json` | Profiles of the 7 brands (source of truth). A brand with a non-empty `to_confirm` is a draft and cannot publish. |
| `schemas/` | JSON Schemas generated from the spec (`python3 -I scripts/build_schemas.py`). Do not edit by hand. |
| `services/cloudflare-worker/` | TypeScript Worker: routing, authentication, per-brand isolation, channel order, rules engine. |
| `../.github/workflows/toodsuite-validate.yml` | CI: spec, schema sync, brand profiles, TypeScript, tests. |

## Run locally

```bash
cd toodsuite/services/cloudflare-worker
npm ci
cp .dev.vars.example .dev.vars   # dev tokens, never committed
npm test
npm run dev                      # http://localhost:8787
```

```bash
curl -s localhost:8787/v1/publishing/jobs \
  -H 'Authorization: Bearer dev-token-change-me' \
  -H 'Idempotency-Key: 6f1c2a0e-0000-4000-8000-000000000001' \
  -H 'Content-Type: application/json' \
  -d '{"target":{"entity_id":"ent_multi_brands_core","brand_id":"brd_leadlike_fr","channels":[{"platform":"facebook","account_id":"fb_page_leadlike_fr","format":"feed_post"}]},"execution":{"mode":"publish_now"},"content_brief":{"topic":"Optimize the first contact","language":"fr","visual_generation":{"enabled":true}}}'
```

## Implemented endpoints

- `POST /v1/publishing/jobs` (dry_run)
- `GET /v1/brands/{brand_id}`, `GET /v1/entities/{entity_id}/brands`
- `GET /v1/brands/{brand_id}/connections` (secret presence and rotation due date, never values)
- `GET /v1/health`

Other routes in the spec return `501 NOT_IMPLEMENTED`.

## Rules enforced by the engine

- Identity and scopes are read from the token only. The `auth` block in the body grants nothing.
- A token only reaches the brands it lists. A brand is only reachable through its entity.
- Channel order: phase 1 (Facebook, Instagram, YouTube), then SoundCloud, then Apple Podcasts and Spotify, then TikTok, then Snapchat. `ENABLED_PHASES` rejects a phase enabled before the previous one.
- Links: the `cta_url` domain must belong to the brand (otherwise `CROSS_BRAND_LINK`). UTM and `brand_id` are added. No link for a brand without a site (HalomotPaz).
- Brand, compliance and brief prohibitions, ignoring accents and case. Forbidden claims by pattern. Hidden instructions in the brief: `PROMPT_INJECTION_SUSPECTED`.
- Human approval is mandatory whenever the brand requires it (Pharmacie Privee), even in `publish_now`.
- Video formats without a provided video: `NEEDS_INPUT` (no video generation).
- Automated email verification is refused. 2FA and CAPTCHA are never bypassed.
- Free ElevenLabs plan: no ElevenLabs media for a commercial brand (`ELEVENLABS_PLAN`). Images: free Gemini (Google AI Studio) first.
- Cost: generation off by default, the brand's R2 assets reused first, brand quotas, `APPROVE_SPEND` before any production that would exceed them.
- Per-brand secrets `<BASE>__<BRAND_ID>` in Cloudflare secrets only, set by the architect (`wrangler secret put`). 90-day rotation tracked by `TOKEN_ROTATION`; an expired token blocks the channel with `PLATFORM_TOKEN_EXPIRED`. Tokens are redacted in logs and errors. Guide: [docs/SECRETS.md](docs/SECRETS.md).
- Assets: an asset stored outside `{brand_id}/`, or produced with another brand's brand kit, is blocked (`CROSS_BRAND_ASSET`).

## Before any real publishing (not done)

1. Direct Graph API / Instagram API adapters (the architect's Meta Developer app) and YouTube Data API (audited Google Cloud project).
2. Tokens in Cloudflare secrets (procedure ready: [docs/SECRETS.md](docs/SECRETS.md)), persistent idempotency (KV or D1), Queues / Cron scheduler.
3. Resolve the brands' `to_confirm` points.
4. `DRY_RUN_ONLY = "false"`, only after the architect's approval.

This repository makes no Cloudflare deployment and no OVH or Salesforce change without an explicit action by the architect.
