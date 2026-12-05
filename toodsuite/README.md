# ToodSuite — moteur de publication multi-marques

## Deux façons d'utiliser ToodSuite

| Parcours | Pour qui | Comment |
| --- | --- | --- |
| **Télécharger le code** | Développeurs, intégrateurs | Cloner ce dossier, lancer le Worker en local avec des valeurs neutres (`.dev.vars.example`), brancher ses propres comptes. Aucune connexion active n'est fournie. |
| **S'inscrire au service en ligne** | Marques et équipes qui ne veulent rien héberger | Inscription sur le site du service hébergé : _domaine à confirmer_. La logique propriétaire, les configurations privées, les clés et toutes les actions payantes restent chez l'opérateur. |

### Ce dépôt public ne contient aucune information de connexion

- Pas de clé API, jeton, mot de passe, endpoint privé, identifiant de compte ou de Page, ni de nom de Flow réel.
- Les identifiants des exemples (`fb_page_100000000001`, `Example_Lead_Routing_Flow`…) sont fictifs.
- La configuration réelle (jetons, adresses d'envoi, `brand_kit_id`, IDs de comptes) vit dans les secrets Cloudflare ou dans un stockage privé, jamais dans Git.
- Toute contribution qui ajoute une donnée de connexion est refusée.

Licence : [GNU AGPL-3.0](LICENSE), éditeur Metaktech Ltd. (Israël).

Moteur API qui reçoit des demandes de contenu, applique l'identité et les garde-fous de chaque marque, puis planifie ou publie sur les pages des marques.

**Répartition des rôles :**
- La **génération** des images, de l'audio et de la vidéo se fait dans le **studio Claude** du projet ToodSuite, par marque, avec le brand kit de la marque (Gemini gratuit via Google AI Studio en priorité pour les images, connecteur ElevenLabs pour la voix, la vidéo et en secours).
- Le **Worker** ne détient aucune clé de génération. Il reçoit les assets produits (`provided_assets`, rôle `final_asset`, rangés sous `{brand_id}/` dans R2). S'il en manque, il répond `NEEDS_INPUT` avec l'action `PRODUCE_MEDIA` et le plan de production.

> **État v0.1 : dry_run uniquement.** Le Worker valide, contrôle et produit le rapport complet (statut, règles, plan de production média pour le studio, lien tracé, coût), mais **ne publie rien**. Aucun adaptateur Meta / YouTube n'est branché et aucun jeton de plateforme n'est configuré. Chaque réponse porte `audit.dry_run_enforced: true` et l'en-tête `X-Dry-Run: true`.

## Contenu

| Dossier | Rôle |
| --- | --- |
| `openapi/social-engine.openapi.yaml` | Contrat d'API (OpenAPI 3.1). `openapi/GAPS.md` liste les décisions et points ouverts. |
| `brands/*.json` | Profils des 7 marques (source de vérité). Une marque avec `to_confirm` non vide est en brouillon et ne peut pas publier. |
| `schemas/` | JSON Schemas générés depuis la spec (`python3 -I scripts/build_schemas.py`). Ne pas éditer à la main. |
| `services/cloudflare-worker/` | Worker TypeScript : routage, authentification, isolation par marque, ordre des canaux, moteur de règles. |
| `../.github/workflows/toodsuite-validate.yml` | CI : spec, synchro des schémas, profils de marque, TypeScript, tests. |

## Lancer en local

```bash
cd toodsuite/services/cloudflare-worker
npm ci
cp .dev.vars.example .dev.vars   # jetons de dev, jamais commités
npm test
npm run dev                      # http://localhost:8787
```

```bash
curl -s localhost:8787/v1/publishing/jobs \
  -H 'Authorization: Bearer dev-token-change-me' \
  -H 'Idempotency-Key: 6f1c2a0e-0000-4000-8000-000000000001' \
  -H 'Content-Type: application/json' \
  -d '{"target":{"entity_id":"ent_multi_brands_core","brand_id":"brd_leadlike_fr","channels":[{"platform":"facebook","account_id":"fb_page_leadlike_fr","format":"feed_post"}]},"execution":{"mode":"publish_now"},"content_brief":{"topic":"Optimiser le premier contact","language":"fr","visual_generation":{"enabled":true}}}'
```

## Endpoints implémentés

- `POST /v1/publishing/jobs` (dry_run)
- `GET /v1/brands/{brand_id}`, `GET /v1/entities/{entity_id}/brands`
- `GET /v1/brands/{brand_id}/connections` (présence des secrets et échéance de rotation, jamais de valeur)
- `GET /v1/health`

Les autres routes de la spec répondent `501 NOT_IMPLEMENTED`.

## Règles appliquées par le moteur

- Identité et scopes lus dans le jeton uniquement. Le bloc `auth` du corps ne donne aucun droit.
- Un jeton n'accède qu'aux marques listées. Une marque n'est accessible que via son entité.
- Ordre des canaux : phase 1 (Facebook, Instagram, YouTube), puis SoundCloud, puis Apple Podcasts et Spotify, puis TikTok, puis Snapchat. `ENABLED_PHASES` refuse une phase activée avant la précédente.
- Liens : le domaine du `cta_url` doit appartenir à la marque (`CROSS_BRAND_LINK` sinon). UTM et `brand_id` sont ajoutés. Pas de lien pour une marque sans site (HalomotPaz).
- Interdits de marque, de conformité et du brief, sans tenir compte des accents ni de la casse. Allégations interdites par motif. Consignes cachées dans le brief → `PROMPT_INJECTION_SUSPECTED`.
- Validation humaine obligatoire dès que la marque l'exige (Pharmacie Privee), même en `publish_now`.
- Formats vidéo sans vidéo fournie → `NEEDS_INPUT` (pas de génération vidéo).
- Vérification e-mail automatisée refusée. 2FA et CAPTCHA ne sont jamais contournés.
- Plan ElevenLabs gratuit : pas de média ElevenLabs pour une marque commerciale (`ELEVENLABS_PLAN`, vérifié Starter le 5 décembre). Images : Gemini gratuit (Google AI Studio) d'abord.
- Coût : génération désactivée par défaut, réutilisation des assets R2 de la marque d'abord, quotas de marque, `APPROVE_SPEND` avant toute production qui dépasse.
- Secrets par marque `<BASE>__<BRAND_ID>` dans les secrets Cloudflare uniquement, posés par l'architecte (`wrangler secret put`). Rotation à 90 jours suivie par `TOKEN_ROTATION` ; jeton expiré → canal bloqué `PLATFORM_TOKEN_EXPIRED`. Jetons masqués dans les journaux et les erreurs. Guide : [docs/SECRETS.md](docs/SECRETS.md).
- Assets : un asset rangé hors de `{brand_id}/`, ou produit avec le brand kit d'une autre marque, est bloqué (`CROSS_BRAND_ASSET`).

## Avant toute publication réelle (non fait)

1. Adaptateurs directs Graph API / Instagram API (app Meta Developer de l'architecte) et YouTube Data API (projet Google Cloud audité).
2. Jetons dans les secrets Cloudflare (procédure prête : [docs/SECRETS.md](docs/SECRETS.md)), idempotence persistante (KV ou D1), planificateur Queues / Cron.
3. Lever les points `to_confirm` des marques.
4. `DRY_RUN_ONLY = "false"`, uniquement après validation de l'architecte.

Aucun déploiement Cloudflare, aucune modification OVH ou Salesforce n'est faite par ce dépôt sans action explicite de l'architecte.
