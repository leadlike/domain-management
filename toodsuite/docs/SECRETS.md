# ToodSuite secrets: Meta app, per-brand tokens, Cloudflare

This guide is public. It does not and must never contain a token, Page ID, account ID, email address
or private URL. Values live **only** in the Cloudflare Worker secrets, and the architect pastes them
personally.

Fixed rules:

- No secret in Git: not on `main`, not on preview branches (`toodsuite/v0.1-dry-run`), not in READMEs,
  not in examples.
- `.dev.vars` (local secrets) is ignored by Git. Only `.dev.vars.example`, with dummy values, is committed.
- The Worker never returns or logs a value: logs and error messages go through `redact()` (`src/secrets.ts`),
  which masks Meta tokens (`EAA…`), Google tokens (`ya29.`, `1//`, `AIza…`), `Bearer …` and the
  `access_token=`, `refresh_token=`, `client_secret=`, `api_key=` parameters.
- 2FA, CAPTCHA and email verification stay with a human. Nothing on that side is automated.
- The Worker stays at `DRY_RUN_ONLY = "true"` until the architect approves otherwise.

## 1. Prepare the Meta app (one app for all brands)

1. On developers.facebook.com, create a **Business** app attached to the **Business portfolio
   (Business Manager) that owns the brands' Pages**. Pharmacie Privee may have its own portfolio
   to isolate it completely.
2. Complete the app identity: name, icon, privacy policy URL, contact email
   (an architect address, never written in this repository).
3. Keep the app in **Development** (test) mode while ToodSuite is in dry_run.
4. Check that each Instagram account is **Business or Creator** and linked to its brand's Facebook Page.
   A personal account cannot publish through the API.

### Minimal permissions (least privilege)

| Use | Permissions |
|---|---|
| List Pages and get their tokens | `pages_show_list` |
| Publish to a Page | `pages_manage_posts`, `pages_read_engagement` |
| Publish to Instagram | `instagram_basic`, `instagram_content_publish` |
| Business attachment (if Meta asks) | `business_management` |

Request nothing else (no ads, no messaging) until it is needed. Permission names change: check them
in the Meta documentation before app review.

## 2. Short token → long token → Page token

The URLs below follow the Meta documentation
([long-lived tokens](https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived),
[access tokens](https://developers.facebook.com/docs/facebook-login/guides/access-tokens)).
Replace `vXX.0` with the current Graph API version. **Verify** at the time you do it.

1. **Short user token** (about 1 h): Graph API Explorer, select the app, tick only the permissions in
   the table, sign in with the Pages admin account.
2. **Long user token** (about 60 days), from a local terminal, never in a committed file:

   ```
   GET https://graph.facebook.com/vXX.0/oauth/access_token
       ?grant_type=fb_exchange_token
       &client_id=<APP_ID>
       &client_secret=<APP_SECRET>
       &fb_exchange_token=<SHORT_TOKEN>
   ```
3. **Page token**, one per brand Page:

   ```
   GET https://graph.facebook.com/vXX.0/me/accounts?access_token=<LONG_TOKEN>
   ```
   The response lists each Page with its `id` and `access_token`. A Page token obtained from a long user
   token normally has no expiry date, but it is invalidated if the password changes, the app is removed
   or permissions change. Hence the 90-day rotation below.
4. The brand's **Instagram ID**:

   ```
   GET https://graph.facebook.com/vXX.0/<PAGE_ID>?fields=instagram_business_account&access_token=<PAGE_TOKEN>
   ```

A sturdier option later: a Business Manager **system user** with a dedicated token.

Never paste these responses into a chat, ticket or commit. Close the terminal once the secrets are set.

## 3. Per-brand secret naming

Convention: `<BASE>__<BRAND_ID_UPPERCASE>`. One brand's secrets never serve another: a
`…__BRD_JERUSALAIME` token does not connect leadlike.fr (automated test).

| Platform | Required secrets |
|---|---|
| Facebook | `META_PAGE_TOKEN__<BRAND>`, `META_PAGE_ID__<BRAND>` |
| Instagram | `META_PAGE_TOKEN__<BRAND>`, `META_IG_USER_ID__<BRAND>` |
| YouTube | `YT_REFRESH_TOKEN__<BRAND>`, `YT_CHANNEL_ID__<BRAND>` |

| Brand | Suffix |
|---|---|
| leadlike.fr | `BRD_LEADLIKE_FR` |
| leadlike.co.il | `BRD_LEADLIKE_CO_IL` |
| metaktech.co.il | `BRD_METAKTECH_CO_IL` |
| webschool.org.il | `BRD_WEBSCHOOL_ORG_IL` |
| HalomotPaz | `BRD_HALOMOTPAZ` |
| jerusalaime | `BRD_JERUSALAIME` |
| Pharmacie Privee | `BRD_PHARMACIE_PRIVEE` |

The suffix is the `brand_id` from `brands/*.json` in uppercase. Check it in the brand's file.

## 4. Paste the secrets (the architect, personally)

From `toodsuite/services/cloudflare-worker`, signed in to the Cloudflare account (`npx wrangler login`):

```
npx wrangler secret put META_PAGE_TOKEN__BRD_LEADLIKE_FR
npx wrangler secret put META_PAGE_ID__BRD_LEADLIKE_FR
npx wrangler secret put META_IG_USER_ID__BRD_LEADLIKE_FR
```

Wrangler asks for the value interactively: paste it at the prompt, never as a command-line argument
(it would stay in shell history). Repeat for each brand and platform.

Warning: `wrangler secret put` on a Worker that does not exist yet creates it. The `toodsuite` Worker is not
deployed yet: wait for the dry_run deployment go-ahead before setting production secrets.

Then check without seeing the values:

```
npx wrangler secret list
GET /v1/brands/brd_leadlike_fr/connections   (API token with the brands:read scope)
```

The `/connections` route only returns `connected`, the names of missing secrets and the rotation due date.

Locally, copy `.dev.vars.example` to `.dev.vars` and put only dummy or test values in it.

## 5. 90-day rotation

After each token is set or renewed, update the **non-secret** `TOKEN_ROTATION` variable in
`wrangler.toml` (dates only, no values):

```toml
TOKEN_ROTATION = '{"META_PAGE_TOKEN__BRD_LEADLIKE_FR": {"renewed_on": "2026-12-10", "due_on": "2027-03-10"}}'
```

`due_on` = `renewed_on` + 90 days (`nextDue()` in `src/secrets.ts`). Effects on jobs:

| State | Effect |
|---|---|
| Secret missing | `CHANNEL_NOT_CONNECTED` warning |
| Due in less than 14 days | `TOKEN_ROTATION_DUE` warning |
| Past due, publishing requested | Channel `BLOCKED`, error `PLATFORM_TOKEN_EXPIRED` (AUTH_OR_CONNECTION), action `REAUTHORIZE_ACCOUNT`, status `BLOCKED_BY_GATE` |

On the ToodSuite API side, a call without a valid token returns `401 UNAUTHENTICATED`, with no detail or value.
Once the adapters exist, a `401` or OAuth error 190 from Meta will give the same `PLATFORM_TOKEN_EXPIRED`
on the channel, with the message passed through `redact()`.

## 6. Architect notes (existing infrastructure, outside ToodSuite)

- Protect the existing MCP Workers (cloudflare, google-admin, ovh, salesforce, sumit, meta) with an access
  token. This repository does not change them: the change is made by the architect or with explicit approval.
- Keep `halomot-paz` intact: it remains the production publisher for HalomotPaz.
- Check the `old-union-8eb4` Worker (routes, bindings, traffic) before any deletion.
- Pharmacie Privee stays behind `BLOCKED_BY_GATE` and human approval, even in `publish_now`.

## 7. Checklist before the first real publish

- [ ] Meta app in Business mode, attached to the right portfolio, identity complete
- [ ] Instagram accounts in Business or Creator mode, linked to the right Page
- [ ] Permissions limited to the table in section 1
- [ ] Page tokens set with `wrangler secret put`, named per brand
- [ ] `TOKEN_ROTATION` up to date (+90 days)
- [ ] `/connections` shows `connected: true` for the target channels
- [ ] `git grep -nE "EAA[A-Za-z0-9]{20}|access_token=|ya29\."` returns nothing on the branch
- [ ] `.dev.vars` absent from `git status`
- [ ] MCP Workers protected by access token, `halomot-paz` intact, `old-union-8eb4` checked
- [ ] A dry_run test job on leadlike.fr: status `READY`, no connection warning
- [ ] Explicit architect approval to set `DRY_RUN_ONLY = "false"`
