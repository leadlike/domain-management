# DNS observed on 30 Nov 2026 (Google Public DNS, cd=1)

Only values actually read are listed. "not read" = the query was rate limited, to redo. Nothing is guessed.

| Domain | NS | MX | SPF / apex TXT | A (apex) | DMARC | DKIM google._domainkey |
|---|---|---|---|---|---|---|
| metaktech.co.il | emerson / mckinley .ns.cloudflare.com | 1 smtp.google.com | `v=spf1 include:_spf.google.com ~all` + google-site-verification | not read | `v=DMARC1; p=none; rua=mailto:maxime@webschool.co.il` | published (v=DKIM1; k=rsa), authenticating in Google Admin |
| leadlike.com | not read | not read | `v=spf1 include:_spf.google.com include:spf.mailjet.com include:amazonses.com ~all` + google-site-verification | not read | not read | not read |
| ulpanmax.com | arya / merlin .ns.cloudflare.com | 1 smtp.google.com | `v=spf1 include:_spf.google.com ~all` | 172.67.170.232, 104.21.28.156 (Cloudflare range) | not read | not read |
| maximeseligman.com | not read | 1 smtp.google.com | not read | not read | no TXT record at `_dmarc` (a leftover CNAME may exist, see domain-state.md) | not read |
| leadlike.co.il | ns1/ns2/ns3.box.co.il | none found | google-site-verification only (no SPF) | 162.159.143.30, 172.66.3.26 (Cloudflare range) | not read | not read |
| ulpanmax.co.il | ns1/ns2/ns3.box.co.il | not read | not read | not read | not read | not read |
| webschool.org.il | not read | not read | not read | not read | not read | not read |
| webschool.co.il | not read | not read | not read | not read | not read | not read |
| howi-le-francais.com | not read | not read | not read | not read | not read | not read |
| leadlike.fr | not read | not read | not read | not read | not read | not read |
| pharmacieprivee.com | not read | not read | not read | not read | not read | not read |
| maxime.tel | Telnic (per earlier notes), not re-read | not read | not read | not read | not read | not read |

## Points to check
- leadlike.co.il and ulpanmax.co.il still answer with the Box nameservers while the earlier notes list Cloudflare zones for them as Active. Either the delegation at Box.co.il was not changed yet, or the earlier notes describe the Cloudflare zone, not the live delegation. Verify before assuming Cloudflare serves them.
- leadlike.co.il has no MX and no SPF: it does not appear to be used for mail.
- ulpanmax.com resolves to Cloudflare addresses, consistent with the Cloudflare zone and the redirect to ulpanmax.co.il.
