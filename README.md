# domain-management

Private backup of Maxime Seligman's domain names, DNS, mail and Google Workspace work.

**No secrets in this repo**: no passwords, codes, private keys, card numbers or API tokens. Only inventory, decisions and public DNS data.

## Contents
- `docs/PROJECT.md`: **start here.** Agency project plan, architecture, MCP connectors status, roadmap, working rules, what is waiting for the owner.
- `toodsuite/`: ToodSuite, moteur de publication multi-marques (spec OpenAPI, profils des 7 marques, Worker TypeScript en dry_run). Voir `toodsuite/README.md`.
- `workers/`: source code of the MCP Cloudflare Workers (Google Admin, SUMIT, OVH, Cloudflare, Salesforce). No secrets.
- `sites/<domain>/`: one folder per website (to be created).
- `docs/domain-state.md`: registrars, DNS location, mail DNS, decisions, renewal alerts (state at 29 Nov 2026).
- `docs/metaktech-co-il.md`: DNS and mail authentication verification for metaktech.co.il (30 Nov 2026).
- `docs/google-workspace-security.md`: Google Workspace cleanup, admin roles, closure notice (30 Nov 2026).
- `docs/todo.md`: remaining tasks and reminders.
- `dns-exports/`: place Cloudflare zone exports here (one `.txt` BIND file per zone).

## Rules
- Mail continuity first: nothing that can interrupt mail.
- Zero deletion before a complete, verified migration.
- Passwords and verification codes are typed by the owner only.
