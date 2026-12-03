# Domain state (updated 29 Nov 2026)

## Owner decisions (29 Nov 2026), binding
- RULE #1: no risk to mail continuity. Take no action that can interrupt mail.
- leadlike.com and ulpanmax.com (recovered) are to become ALIAS domains of webschool.org.il (target primary). Do not do this until access to webschool.org.il AND its DNS is confirmed and nothing breaks.
- pharmacieprivee.com (and www.pharmacieprivee.com) must be kept DIFFERENTLY: NOT as an alias domain. Do not remove or convert it until a separate arrangement is decided.
- Primary domain stays webschool.co.il until access to that domain is obtained. Do not touch webschool.co.il or its DNS.
- Make no change to Google domains (removals/conversions) before the above checks.
- broz.in: dropped by the owner. Do NOT re-add it.

## Registrars
- Box.co.il: webschool.org.il, leadlike.co.il, ulpanmax.co.il, webschool.co.il.
- OVH (holder Metaktech Ltd.): leadlike.com, ulpanmax.com, maximeseligman.com, howi-le-francais.com, leadlike.fr, maxime.tel, pharmacieprivee.com, webschool.ac.
- metaktech.co.il: DNS on Cloudflare (see `metaktech-co-il.md`); registrar to confirm.
- Real expiry dates: verified via registry RDAP (OVH displays stale values). howi-le-francais.com expires 8 Aug 2027.
- OVH auto-renew on leadlike.com failed ("error has occurred setting up renewal"): to retry. Also retry for ulpanmax.com and maximeseligman.com, and check transfer lock on all.

## DNS location
- Cloudflare zones Active: leadlike.com, ulpanmax.com, maximeseligman.com, leadlike.co.il, ulpanmax.co.il, webschool.org.il, webschool.co.il (untouched), metaktech.co.il.
- Moved to Cloudflare nameservers on 29 Nov: howi-le-francais.com, leadlike.fr (mail OVH + site records preserved, DNS only), pharmacieprivee.com (OVH change submitted, status Enabling; zone parity checked).
- maxime.tel: stays on Telnic nameservers (Cloudflare cannot replicate).
- webschool.ac: expired, not connected.
- To re-test after propagation: site and mail for howi-le-francais.com, leadlike.fr, pharmacieprivee.com.
- webschool.org.il: DNS in Cloudflare (MX smtp.google.com, SPF google, google-site-verification). Registrar Box.co.il, access still to confirm.

## Mail DNS
- ulpanmax.com: MX Google, SPF Google, DMARC p=none, google._domainkey TXT.
- maximeseligman.com: MX Google, SPF Google, google._domainkey TXT. Leftover emailowl CNAMEs (dkim._domainkey, _dmarc) to replace with a real DMARC.
- leadlike.com: 5 Google MX, SPF google+mailjet+amazonses, DMARC p=reject (verify Mailjet/SES DKIM).
- webschool.org.il: add DMARC and DKIM.
- DKIM Google authenticating for maximeseligman.com, ulpanmax.com and metaktech.co.il.
- Salesforce WebSchool org: DKIM key ulpanmax1 for ulpanmax.co.il ACTIVE; Email Relay via Google tested OK.

## Redirects tested OK
- leadlike.com -> leadlike.co.il ; ulpanmax.com -> ulpanmax.co.il.

## Google Workspace
- Primary webschool.co.il. maximeseligman.com = alias domain of webschool.co.il.
- Licenses: 300 (Nonprofits), 39 assigned at that date. The card on file in Google Admin was EXPIRED: owner must update it.
- Users renamed (old addresses kept as alternate emails): max@webschool.co.il, cecile@webschool.co.il, contact.ulpanmax@webschool.co.il.
- leadlike.com and ulpanmax.com still SECONDARY domains.
- Do NOT remove any other domain (fastcall.me, pharmacieprivee.com, www.pharmacieprivee.com, relance.me, yavniel.org, leadlike.com, ulpanmax.com).

## OVH, verified through the OVH connector (3 Dec 2026)
Contact for all: rs63967-ovh. Automatic renewal active on all, period 12 months.
| Domain | Expiration (OVH service info) |
|---|---|
| leadlike.com | 2028-03-01 (created/transferred 2026-11-28) |
| maximeseligman.com | 2028-02-06 (2026-11-28) |
| ulpanmax.com | 2028-02-24 (2026-11-28) |
| leadlike.fr | 2027-03-01 |
| pharmacieprivee.com | 2027-01-26 |
| howi-le-francais.com | 2027-08-08 |
| maxime.tel | 2027-03-23 (Cloudflare zone still pending: nameservers still at Telnic) |

Cloudflare zones listed through the Cloudflare connector (3 Dec 2026): 12 zones; 11 active, maxime.tel pending.
