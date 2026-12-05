# toodsuite.com : site public de ToodSuite

Site statique (HTML, CSS, un petit script) servi par Cloudflare Pages, en français, anglais et hébreu.
Aucun framework, aucune dépendance npm, aucun traceur, aucun cookie.

| Dossier | Rôle |
|---|---|
| `public/` | Sortie servie par Pages : `fr/`, `en/`, `he/` (même structure), `404.html`, `assets/`, `_headers` (CSP stricte), `_redirects`, `sitemap.xml`, `robots.txt` |
| `functions/api/waitlist.ts` | Pages Function de la liste d'attente (`GET` = état, `POST` = inscription) |
| `migrations/0001_waitlist.sql` | Table D1 `waitlist` |
| `wrangler.toml` | Configuration Pages : `WAITLIST_ENABLED = "false"`, liaison D1 `WAITLIST_DB` |

Les pages HTML sont générées par `toodsuite/scripts/build_site.py` pour garder les trois langues alignées,
puis commitées. Pages ne lance aucune étape de build. Après une modification du texte :

```bash
python3 -I toodsuite/scripts/build_site.py          # régénère public/
python3 -I toodsuite/scripts/build_site.py --check  # vérifie que public/ est à jour
```

## Aperçu local

```bash
cd sites/toodsuite.com
npx wrangler d1 migrations apply toodsuite-waitlist --local
npx wrangler pages dev                                    # http://localhost:8788, liste fermée
npx wrangler pages dev --binding WAITLIST_ENABLED=true    # pour tester l'inscription en local
```

## Projet Cloudflare Pages (à créer par l'architecte)

Connect to Git → `leadlike/domain-management`, nom `toodsuite`, Root directory `sites/toodsuite.com`,
Build command vide, Build output directory `public`. Liaison D1 : variable `WAITLIST_DB`, base
`toodsuite-waitlist` (`npx wrangler d1 create toodsuite-waitlist`, puis remplacer `{{D1_DATABASE_ID}}`
dans `wrangler.toml`).

## Gates (décision humaine, jamais automatique)

- **Liste d'attente :** `WAITLIST_ENABLED` reste `"false"`. Le passer à `"true"` collecte des données
  personnelles de vraies personnes : accord de Maxime requis, adresse de contact renseignée avant.
  Fermée, `POST /api/waitlist` répond 404 et n'écrit rien.
- **Production, domaine personnalisé, DNS, fusion sur `main` :** uniquement après validation de l'aperçu.
- La fonction n'envoie aucun e-mail et ne transmet rien à un CRM. Le passage vers Salesforce relève du
  projet CRM & Business, plus tard.

## Valeurs encore ouvertes

| Valeur | Où | Décision |
|---|---|---|
| `{{REPO_URL}}` | page Code ouvert | Dépôt public du code (décision A5) |
| `{{CONTACT_ADDRESS}}` | mentions légales, confidentialité | Adresse de rôle sur un domaine Workspace |
| `{{D1_DATABASE_ID}}` | `wrangler.toml` | Après création de la base D1 |

Décidé : licence GNU AGPL-3.0 (`toodsuite/LICENSE`), éditeur Metaktech Ltd. (Israël), hébergeur Cloudflare,
origine canonique `https://toodsuite.com`.
