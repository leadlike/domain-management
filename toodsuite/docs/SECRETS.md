# Secrets ToodSuite : app Meta, jetons par marque, Cloudflare

Ce guide est public. Il ne contient et ne doit jamais contenir de jeton, d'identifiant de Page,
d'identifiant de compte, d'adresse e-mail ou d'URL privée. Les valeurs vivent **uniquement** dans
les secrets du Worker Cloudflare, et c'est l'architecte qui les colle lui-même.

Règles fixes :

- Aucun secret dans Git : ni sur `main`, ni sur les branches de préversion (`toodsuite/v0.1-dry-run`),
  ni dans les README, ni dans les exemples.
- `.dev.vars` (secrets locaux) est ignoré par Git. Seul `.dev.vars.example`, avec des valeurs factices, est commité.
- Le Worker ne renvoie et ne journalise jamais une valeur : les journaux et les messages d'erreur passent
  par `redact()` (`src/secrets.ts`), qui masque les jetons Meta (`EAA…`), Google (`ya29.`, `1//`, `AIza…`),
  `Bearer …` et les paramètres `access_token=`, `refresh_token=`, `client_secret=`, `api_key=`.
- 2FA, CAPTCHA et vérifications e-mail restent faits par un humain. Rien n'est automatisé de ce côté.
- Le Worker reste en `DRY_RUN_ONLY = "true"` tant que l'architecte n'a pas donné son accord.

## 1. Préparer l'app Meta (une seule app pour toutes les marques)

1. Sur developers.facebook.com, créer une app de type **Business**, rattachée au **portefeuille Business
   (Business Manager) qui possède les Pages des marques**. Pharmacie Privee peut avoir son propre portefeuille
   si l'on veut l'isoler complètement.
2. Compléter l'identité de l'app : nom, icône, URL de politique de confidentialité, e-mail de contact
   (une adresse de l'architecte, jamais écrite dans ce dépôt).
3. Laisser l'app en mode **Développement** (test) tant que ToodSuite est en dry_run.
4. Vérifier que chaque compte Instagram est en **Business ou Creator** et relié à la Page Facebook de sa marque.
   Un compte personnel ne peut pas publier par l'API.

### Permissions minimales (moindre privilège)

| Usage | Permissions |
|---|---|
| Lister les Pages et obtenir leurs jetons | `pages_show_list` |
| Publier sur une Page | `pages_manage_posts`, `pages_read_engagement` |
| Publier sur Instagram | `instagram_basic`, `instagram_content_publish` |
| Rattachement Business (si demandé par Meta) | `business_management` |

Ne rien demander d'autre (pas de pubs, pas de messagerie) tant que ce n'est pas utile. Les noms de permissions
évoluent : les relire dans la documentation Meta avant la revue d'app.

## 2. Jeton court → jeton long → jeton de Page

Les URL ci-dessous suivent la documentation Meta
([jetons longue durée](https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived),
[jetons d'accès](https://developers.facebook.com/docs/facebook-login/guides/access-tokens)).
Remplacer `vXX.0` par la version courante de la Graph API. **À vérifier** au moment de le faire.

1. **Jeton utilisateur court** (environ 1 h) : Graph API Explorer, sélectionner l'app, cocher uniquement
   les permissions du tableau, se connecter avec le compte administrateur des Pages.
2. **Jeton utilisateur long** (environ 60 jours), depuis un terminal local, jamais dans un fichier commité :

   ```
   GET https://graph.facebook.com/vXX.0/oauth/access_token
       ?grant_type=fb_exchange_token
       &client_id=<APP_ID>
       &client_secret=<APP_SECRET>
       &fb_exchange_token=<JETON_COURT>
   ```
3. **Jeton de Page**, un par Page de marque :

   ```
   GET https://graph.facebook.com/vXX.0/me/accounts?access_token=<JETON_LONG>
   ```
   La réponse liste chaque Page avec son `id` et son `access_token`. Un jeton de Page obtenu depuis un jeton
   utilisateur long n'a en principe pas de date d'expiration, mais il est invalidé si le mot de passe change,
   si l'app est retirée ou si les droits changent. D'où la rotation à 90 jours ci-dessous.
4. **Identifiant Instagram** de la marque :

   ```
   GET https://graph.facebook.com/vXX.0/<PAGE_ID>?fields=instagram_business_account&access_token=<JETON_DE_PAGE>
   ```

Alternative plus robuste plus tard : un **utilisateur système** du Business Manager avec un jeton dédié.

Ne jamais coller ces réponses dans un chat, un ticket ou un commit. Fermer le terminal une fois les secrets posés.

## 3. Nommage des secrets par marque

Convention : `<BASE>__<BRAND_ID_EN_MAJUSCULES>`. Les secrets d'une marque ne servent jamais à une autre :
un jeton `…__BRD_JERUSALAIME` ne connecte pas leadlike.fr (test automatique).

| Plateforme | Secrets requis |
|---|---|
| Facebook | `META_PAGE_TOKEN__<MARQUE>`, `META_PAGE_ID__<MARQUE>` |
| Instagram | `META_PAGE_TOKEN__<MARQUE>`, `META_IG_USER_ID__<MARQUE>` |
| YouTube | `YT_REFRESH_TOKEN__<MARQUE>`, `YT_CHANNEL_ID__<MARQUE>` |

| Marque | Suffixe |
|---|---|
| leadlike.fr | `BRD_LEADLIKE_FR` |
| leadlike.co.il | `BRD_LEADLIKE_CO_IL` |
| metaktech.co.il | `BRD_METAKTECH_CO_IL` |
| webschool.org.il | `BRD_WEBSCHOOL_ORG_IL` |
| HalomotPaz | `BRD_HALOMOTPAZ` |
| jerusalaime | `BRD_JERUSALAIME` |
| Pharmacie Privee | `BRD_PHARMACIE_PRIVEE` |

Le suffixe est le `brand_id` de `brands/*.json` en majuscules. Le vérifier dans le fichier de la marque.

## 4. Coller les secrets (l'architecte, lui-même)

Depuis `toodsuite/services/cloudflare-worker`, connecté à son compte Cloudflare (`npx wrangler login`) :

```
npx wrangler secret put META_PAGE_TOKEN__BRD_LEADLIKE_FR
npx wrangler secret put META_PAGE_ID__BRD_LEADLIKE_FR
npx wrangler secret put META_IG_USER_ID__BRD_LEADLIKE_FR
```

Wrangler demande la valeur de façon interactive : la coller à l'invite, jamais en argument de ligne de commande
(elle resterait dans l'historique du shell). Répéter pour chaque marque et chaque plateforme.

Attention : `wrangler secret put` sur un Worker qui n'existe pas encore le crée. Le Worker `toodsuite` n'est pas
encore déployé : attendre le feu vert de déploiement en dry_run avant de poser les secrets de production.

Vérifier ensuite sans voir les valeurs :

```
npx wrangler secret list
GET /v1/brands/brd_leadlike_fr/connections   (jeton d'API avec le scope brands:read)
```

La route `/connections` ne renvoie que `connected`, les noms des secrets manquants et l'échéance de rotation.

En local, copier `.dev.vars.example` vers `.dev.vars` et n'y mettre que des valeurs factices ou de test.

## 5. Rotation à 90 jours

Après chaque pose ou renouvellement d'un jeton, mettre à jour la variable **non secrète** `TOKEN_ROTATION`
dans `wrangler.toml` (des dates, aucune valeur) :

```toml
TOKEN_ROTATION = '{"META_PAGE_TOKEN__BRD_LEADLIKE_FR": {"renewed_on": "2026-12-10", "due_on": "2027-03-10"}}'
```

`due_on` = `renewed_on` + 90 jours (`nextDue()` dans `src/secrets.ts`). Effets sur les jobs :

| État | Effet |
|---|---|
| Secret absent | Avertissement `CHANNEL_NOT_CONNECTED` |
| Échéance dans moins de 14 jours | Avertissement `TOKEN_ROTATION_DUE` |
| Échéance dépassée, publication demandée | Canal `BLOCKED`, erreur `PLATFORM_TOKEN_EXPIRED` (AUTH_OR_CONNECTION), action `REAUTHORIZE_ACCOUNT`, statut `BLOCKED_BY_GATE` |

Côté API ToodSuite, un appel sans jeton valide répond `401 UNAUTHENTICATED`, sans détail ni valeur.
Quand les adaptateurs existeront, un `401` ou l'erreur OAuth 190 renvoyé par Meta donnera le même
`PLATFORM_TOKEN_EXPIRED` sur le canal, avec le message passé par `redact()`.

## 6. Notes de l'architecte (infra existante, hors ToodSuite)

- Protéger les Workers MCP existants (cloudflare, google-admin, ovh, salesforce, sumit, meta) par un jeton
  d'accès. Ce dépôt ne les modifie pas : changement à faire par l'architecte ou avec son accord explicite.
- Garder `halomot-paz` intact : il reste l'éditeur en production de HalomotPaz.
- Vérifier le Worker `old-union-8eb4` (routes, liaisons, trafic) avant toute suppression.
- Pharmacie Privee reste derrière `BLOCKED_BY_GATE` et une validation humaine, même en `publish_now`.

## 7. Liste de contrôle avant le premier envoi réel

- [ ] App Meta en mode Business, rattachée au bon portefeuille, identité complète
- [ ] Comptes Instagram en Business ou Creator, reliés à la bonne Page
- [ ] Permissions limitées au tableau de la section 1
- [ ] Jetons de Page posés avec `wrangler secret put`, nommés par marque
- [ ] `TOKEN_ROTATION` à jour (+90 jours)
- [ ] `/connections` affiche `connected: true` pour les canaux visés
- [ ] `git grep -nE "EAA[A-Za-z0-9]{20}|access_token=|ya29\."` ne renvoie rien sur la branche
- [ ] `.dev.vars` absent de `git status`
- [ ] Workers MCP protégés par jeton d'accès, `halomot-paz` intact, `old-union-8eb4` vérifié
- [ ] Un job de test en dry_run sur leadlike.fr : statut `READY`, aucun avertissement de connexion
- [ ] Accord explicite de l'architecte pour passer `DRY_RUN_ONLY = "false"`
