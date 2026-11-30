# metaktech.co.il: DNS and mail authentication (verified 30 Nov 2026)

Checked with Google Public DNS (cd=1, to bypass stale negative caches after the delegation change).

| Item | Value |
|---|---|
| Nameservers | emerson.ns.cloudflare.com, mckinley.ns.cloudflare.com |
| MX | 1 smtp.google.com |
| SPF (TXT apex) | `v=spf1 include:_spf.google.com ~all` |
| DKIM | `google._domainkey` TXT published (v=DKIM1; k=rsa); Google Admin shows "Authenticating email with DKIM" |
| DMARC | `_dmarc` TXT `v=DMARC1; p=none; rua=mailto:maxime@webschool.co.il` |
| Also in apex TXT | google-site-verification |
| DNSSEC | not enabled |

Note: some resolvers may briefly show the old `box.co.il` delegation (negative cache) after the move to Cloudflare.

## Next
1. Send a test mail from maxime@metaktech.co.il to an external Gmail, check SPF/DKIM/DMARC = PASS in "Show original".
2. After 2 to 4 weeks of DMARC reports, move to `p=quarantine`.
3. Enable DNSSEC at Cloudflare and add the DS record at the registrar.
