# Leadlike.fr: "Lean Launch" web agency, specification

Status: draft 2026-12-03. Owner: Maxime. Design by Gemini; Claude = infrastructure and backend.

## Promise
A person with a business idea types a domain name, gets a free-domain check, then a launch kit and a live site, to test the market fast. French site, English version only. No Hebrew, no Salesforce, no city mention.

## Flow
1. Domain check (done: `functions/api/check.js`, RDAP then DNS-over-HTTPS).
2. Short form: activity in one sentence, audience, tone, language (FR/EN), e-mail.
3. Kit generation: page texts, SEO keywords, title and meta description, 6-10 free stock photos matched to the activity (Pexels API), colors and fonts.
4. Site assembly from a fixed template, preview on `<id>.leadlike.fr`.
5. Payment, then domain registration (OVH API), Pages project, DNS, HTTPS, go live.
6. Customer area: magic-link login by e-mail (no password), list of domains, renewal toggle, DNS records, site status, invoices.

## Architecture (all Cloudflare, no Salesforce)
- Front: static page `sites/leadlike.fr/index.html` (Gemini).
- Backend: Pages Functions in `sites/leadlike.fr/functions/api/*`.
- Data: Cloudflare D1 (customers, orders, domains, sessions).
- Kit text: LLM API call from a Function (key stored as Pages secret).
- Images: Pexels API (free key). Store photo id + credit; check Pexels license terms before launch.
- Domains: OVH API (check, order, renew, DNS) via the existing OVH Worker logic.
- Sites for customers: one Pages project per customer or one multi-tenant Worker serving `<id>.leadlike.fr` and custom domains (decide: multi-tenant is cheaper, one Pages project each is simpler).
- Billing: SUMIT invoice (open decision).
- Alerts: expiry reminders by e-mail at 90/30/7 days.

## Open decisions (Maxime)
1. Payment method and price shown on the page.
2. Registrant of the domain is the customer (legal): collect identity at order.
3. LLM provider and budget per kit.
4. Multi-tenant Worker vs one Pages project per site.

## Needs from Maxime
- Free Pexels API key.
- LLM API key (or choose provider).
- OVH account credit for registrations.

## Phases
A. Real kit generation on a test idea, preview only (no payment).
B. Orders: D1 + payment + OVH registration.
C. Customer area (magic link).
D. Renewal alerts, backups, abuse controls (Turnstile, rate limits, banned categories).
