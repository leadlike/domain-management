# PROJECT: virtual web agency on leadlike.fr (source of truth)

Read this file first at the start of every session. Update it at the end of every work block.
Goal of the owner: reduce human steps to the minimum. Idea -> live site in minutes, with domain, DNS, mail, invoicing and renewal handled by Claude through MCP connectors, with no dependency on any workstation.

Legend: [CLAUDE] = Claude does it alone. [MAXIME] = needs the owner (passkey, login, payment, decision). Keep [MAXIME] steps to the strict minimum and batch them.

## Architecture (decided 3 Dec 2026)
- Code: ONE existing GitHub repo (`leadlike/domain-management`, no new repos; the account stays at 26). One folder per site under `sites/<domain>/`.
- Hosting: Cloudflare Pages (free; static requests free and unlimited; limits 500 builds/month and 100 Pages projects per account). Each Pages project points to the same repo with its own root directory.
- DNS: Cloudflare. Registrar: OVH (domains) and Box (.co.il / .org.il). Invoicing: SUMIT. Mail: Google Workspace. Data and logic for students: Salesforce (WebSchool production org, nonprofit edition).
- No WordPress. Dynamic features (login, forms, student space) = Cloudflare Workers calling Salesforce through one integration user. Students never take a Salesforce license. Passwordless login (email link or Google), never our own password storage.
- Forms: Turnstile (free anti-bot) + Worker -> Salesforce (web-to-lead, web-to-case). Email-to-case: Cloudflare Email Routing -> Salesforce routing address.
- ChatGPT Sites is NOT used for hosting any more (no MCP, no API, unreliable). Claude generates the HTML/CSS itself. The 7 existing ChatGPT sites must be migrated once (needs the owner's Chrome).
- Exit strategy: sites are static code in Git; domains stay at OVH; republishing elsewhere is possible in minutes.

## MCP connectors (one Cloudflare Worker each, secrets stored in Cloudflare, never in Git)
| Connector | Worker URL | Status |
|---|---|---|
| Google Admin | google-admin-mcp.maxime-507.workers.dev | working |
| SUMIT | sumit-mcp.maxime-507.workers.dev | working (reads OK; expense creation blocked: SUMIT "Expenses" module not active) |
| OVH | ovh-mcp.maxime-507.workers.dev | working (3 Dec) |
| Cloudflare | cloudflare-mcp.maxime-507.workers.dev | working (DNS, zones, Pages). Worker-deploy tools added in `workers/cloudflare-mcp.js`: needs token permission "Account > Workers Scripts > Edit", then re-paste code once |
| Salesforce | salesforce-mcp.maxime-507.workers.dev | WORKING (deployed 2026-12-03). Org Webschool, Enterprise Edition, prod, instance GBR54, 110,000 API calls/day, 10 Salesforce licenses (8 used), data 10.4 GB. External Client App `claude_mcp`, client credentials, run-as maxime@webschool.co.il (to replace by a dedicated integration user) |
| GitHub | built-in Claude GitHub App (already installed) | working for pushes to private repos; no separate MCP needed |

Worker source code is in `workers/`. Secrets per Worker: see the first line of each file.

## Roadmap
### Phase 0: finish the plumbing (current)
- [x] OVH, SUMIT, Google Admin, Cloudflare connectors.
- [ ] [MAXIME] Cloudflare token: add "Workers Scripts: Edit"; re-paste `workers/cloudflare-mcp.js`; reconnect the connector. Then [CLAUDE] creates every future Worker itself.
- [x] [MAXIME] Log in to the WebSchool Salesforce org (passkey) in the Chrome tab Claude uses. [CLAUDE] then creates the External Client App (client credentials), reads the My Domain URL, deploys `salesforce-mcp`, sets the MCP token.
- [x] [MAXIME] paste the two Salesforce secrets (consumer key/secret) into the Worker. [CLAUDE] does the rest and tests (`sf_org_info`, `sf_limits`).
- [x] [CLAUDE] check Salesforce API limits and edition (Company Information) and record them here.

### Phase 1: pilot site leadlike.fr (Salesforce consulting + agency showcase)
Definition of done: https://leadlike.fr serves the site over HTTPS from Cloudflare Pages; contact form with Turnstile creates a Lead in Salesforce; mail on leadlike.fr unchanged.
- [ ] [CLAUDE] generate site in `sites/leadlike.fr/` (EN, FR later), SEO files, privacy page.
- [ ] [MAXIME, once] authorize Cloudflare to read GitHub (Pages > Connect to Git).
- [ ] [CLAUDE] create Pages project (root dir `sites/leadlike.fr`), attach domain, keep existing mail DNS records.
- [ ] [CLAUDE] Worker + Turnstile + web-to-lead.

### Phase 2: WebSchool site (Hebrew RTL first, English), contact + email-to-case.
### Phase 3: UlpanMax student space (accounts, progress, homework, grades, diploma). See `claude/ulpanmax-roadmap.md` in the Claude Project and the Salesforce track C there.
### Phase 4: agency offer (500 NIS site + domain in under 10 minutes): intake form -> domain purchase via OVH API (needs payment confirmation by the owner) -> site generation -> DNS -> invoice via SUMIT -> renewal tracking.

## Working rules (to avoid projects running out of steam)
1. One active project at a time. No new side-front without the owner's explicit OK.
2. Every step has a definition of done. A step is closed only when verified (test run, URL opened).
3. Claude updates this file and `docs/todo.md` at the end of every work block, and pushes.
4. When a step waits for the owner, create a scheduled reminder and list it under "Waiting for Maxime".
5. Never put secrets in Git. Tokens live in Cloudflare Worker secrets only.

## Waiting for Maxime
- Salesforce login (passkey) so Claude can create the External Client App.
- Cloudflare token edit (Workers Scripts: Edit) + one last code paste.
- Delete the now-useless GitHub token `claude-mcp` (https://github.com/settings/personal-access-tokens/24199536) and the expired `cloudshell-tgbot`.
- 2-step verification / passkeys on OVH, Cloudflare, GitHub, Google admin.
- Update the expired card in Google Admin.

## Decision 2026-12-03: split of roles for websites
- Claude does NOT design sites. Gemini (or ChatGPT) produces the HTML/design from a brief; Claude does infrastructure, architecture, specs, deployment, DNS, backend (Pages Functions / Workers), checks.
- Handover: the generated file is saved in `sites/<domain>/index.html`; Claude wires it to real backends and deploys through Cloudflare Pages.
- leadlike.fr (live): design by Gemini, real domain availability via `functions/api/check.js` (RDAP, then DNS-over-HTTPS). The generated file originally simulated availability with a hash; replaced.
- leadlike.fr = pure web agency (type a domain, get a site). Not Salesforce. Open: order flow (email + payment via SUMIT), domain registration at OVH API, site generation pipeline, price display.
- Pages project `leadlike-fr` (root dir `sites/leadlike.fr`), domains leadlike.fr + www. Mail DNS untouched.


## Decision 2026-12-03: WebSchool chat (light, no Salesforce LWC)
- Replaces the LWC/Apex design (removed). Chat for interested visitors, built in `sites/webschool-chat/` (Cloudflare Pages + Functions): `/api/chat` calls Gemini (key = Pages secret `GEMINI_API_KEY`, pasted by Maxime), `/api/lead` posts a Web-to-Lead to the WebSchool org (oid 00D4J000000G4y8, Lead fields Program__c, Spoken_Language__c, etc.).
- The bot takes NO decision and invents no price or date. The visitor confirms with a button before anything is sent.
- Pages project `webschool-chat` (same repo, root_dir sites/webschool-chat). No new GitHub repository.

## Decision 2026-12-04: leadlike.fr homepage and brand (live)
- Homepage in "tu", form asks project + target only (no domain name); the brief is shown on screen, no endpoint yet. No Gemini/ChatGPT flow: Claude publishes on Cloudflare.
- Logo: bold wordmark "Leadlike", gray #4a4d4f + blue #0072bc, no tagline (sites/leadlike.fr/logo-leadlike.png, PNG only, no vector yet). INPI filing noted in docs/todo.md.
- Visual language taken from the Gemini visuals chosen by Maxime: yellow #ffd23f, coral #ff6b57, blue, cream background, Poppins (self-hosted in assets/fonts), bulb and rocket illustrations (assets/). Only the homepage uses it; blog pages still use "vous" and the old style.
- Open: brief-sending (Worker + Turnstile + Salesforce web-to-lead), blog in "tu" with new style, hreflang (needs /en/ URLs), vector logo.

## Decision 2026-12-05: ToodSuite (multi-brand publishing engine) lives in `toodsuite/`
- Same repo, no new GitHub repository (rule of 3 Dec). Folder `toodsuite/`: OpenAPI 3.1 contract, `brands/*.json` for the 7 brands, JSON Schemas, Cloudflare Worker in TypeScript, CI `.github/workflows/toodsuite-validate.yml`.
- State: dry_run only. No Meta/YouTube adapter, no platform token, no deployment. `DRY_RUN_ONLY = "true"` in wrangler.toml.
- Channel order: Facebook, Instagram, YouTube, then SoundCloud, Apple Podcasts and Spotify, TikTok, Snapchat. Free and scheduled first; Gemini/ElevenLabs only when asked and within brand budget.
- `halomot-paz/` stays the live publisher for HalomotPaz for now; convergence with ToodSuite later.
- Media generation (images, audio, video) happens in the Claude project studio with one ElevenLabs brand kit per brand, never in the Worker (no Gemini/ElevenLabs key in the Worker). Worker answers NEEDS_INPUT + PRODUCE_MEDIA with the plan, then accepts final assets stored under `{brand_id}/` in R2.
- Free first: images via free Google AI Studio Gemini key (no billing account linked); ElevenLabs account is Starter (checked 5 Dec, commercial use OK); studio checks credits before each production and gates under 20% left. Free-plan ElevenLabs media never used for commercial brands.
- Platform secrets: one Meta Business app; per-brand Cloudflare secrets `<BASE>__<BRAND_ID>` pasted by the architect with `wrangler secret put` (never in Git, `.dev.vars` ignored); 90-day rotation tracked in non-secret `TOKEN_ROTATION`; tokens redacted from logs and errors. Guide: `toodsuite/docs/SECRETS.md`.
- Open questions: see `toodsuite/openapi/GAPS.md` sections 5, 10, 11, 12 and 13.
