# ToodSuite API v0.1 : écarts, incohérences et décisions

Ce document accompagne `openapi.yaml`. Tout ce qui est marqué **[HYPOTHÈSE]** dans la spec est récapitulé ici, à valider.

## Contenu du dossier

| Fichier | Rôle |
| --- | --- |
| `openapi.yaml` | Spec OpenAPI 3.1 complète (validée avec `openapi-spec-validator`) |
| `schemas/brand-profile.schema.json` | JSON Schema autonome du profil de marque (pour la CI du dépôt `brands/*.json`) |
| `schemas/publishing-job.schema.json` | JSON Schema autonome de la requête `POST /publishing/jobs` |
| `brands/*.json` | Les 7 profils de marque, validés contre le schéma |

Contrôles automatiques passés : les 6 exemples (planification, publish_now avec et sans site, réponse planifiée, réponse bloquée, 7 marques) sont valides. Trois règles sont rejetées par le schéma seul : `schedule` sans `scheduled_at`, `allow_automated_email_verification: true`, et `compliance_strict_mode` sans approbation humaine.

## 1. Incohérences du contrat d'origine

1. **Idempotence en double.** `Idempotency-Key` (en-tête) et `idempotency_key` (corps). Décision : l'en-tête fait foi. Le champ du corps est déprécié et doit être égal à l'en-tête, sinon `400`. Même chose pour `request_id` et `X-Request-Id`.
2. **Format de la clé.** L'en-tête exige un UUID v4, mais l'exemple utilise `idem_20261205_004812`. Décision : chaîne opaque de 8 à 255 caractères, UUID v4 recommandé.
3. **Pas d'endpoint de lecture.** Avec une réponse `202`, un appelant sans `callback_url` ne peut jamais connaître le résultat. Ajouts : `GET /publishing/jobs/{job_id}` et `GET /publishing/jobs`.
4. **`200` ou `202` ?** Non précisé. Décision : `202` pour un traitement asynchrone, `200` pour `dry_run` et pour un rejeu idempotent (en-tête `Idempotent-Replayed: true`).
5. **Statuts.** `PARTIAL_SUCCESS` et `FAILED` manquent dans la liste du projet. Il manque aussi un statut "en cours" pour une réponse `202`. Ajouts : `QUEUED`, `PROCESSING`, `CANCELLED`.
6. **Deux `401` différents.** Une erreur `401` peut venir de l'API (jeton de l'appelant) ou de Meta (`PLATFORM_TOKEN_EXPIRED`). Un client HTTP générique va croire que son propre jeton est invalide. Proposition : `UNAUTHENTICATED` en `401`, et `PLATFORM_TOKEN_EXPIRED` en `409` ou `424`. **Décision de Maxime : on garde `401`.** Pour distinguer les deux cas, regarder `error.code` et `error.category` (`AUTH_OR_CONNECTION`).
7. **Fuseau horaire.** `scheduled_at` porte déjà `+01:00` et `timezone` est fourni en plus. Décision : le décalage de `scheduled_at` fait foi. Un écart déclenche l'avertissement `TIMEZONE_OFFSET_MISMATCH`.
8. **`require_human_approval: false` dans l'exemple bloqué.** Ce n'est pas une contradiction (une violation de règle bloque quand même), mais il faut le documenter. C'est fait.
9. **`by_channel` indexé par plateforme.** Deux Pages Facebook dans un même job sont impossibles. À indexer par `account_id` en v1.1.
10. **Deux formes de profil de marque.** `gemini_visual_identity` (exemple des 7 marques) et `visual_engine` (exemple HalomotPaz). Décision : on garde `gemini_visual_identity` et on y ajoute `aspect_ratios`.
11. **Création de marque en lot.** L'exemple envoie `{entity_id, brands:[...]}` alors que `entity_id` est déjà dans le chemin. Décision : lot accepté (20 marques au plus, atomique), `entity_id` du corps toléré s'il est égal au chemin.
12. **Champs obligatoires assouplis.** Les exemples `publish_now` n'ont ni `requester` ni `objective`. Ils sont devenus facultatifs : l'appelant est déduit du jeton et la langue vient de la `locale` de la marque. L'exemple Google Workspace n'a pas de bloc `execution`, qui reste obligatoire.
13. **`account_id` mixtes.** Le contrat utilise des ID numériques (`fb_page_100000000001`), l'exemple Workspace des slugs (`fb_page_leadlike_fr`). Les deux sont acceptés.
14. Typo dans la copie d'exemple : "stockez votre surplus et **lisser**" → "lissez".

## 2. Sécurité et garde-fous (décisions fermes)

- **Le bloc `auth` du corps n'a aucune valeur d'autorisation.** L'identité et les scopes viennent uniquement du jeton (SSO Google Workspace OIDC pour les humains, jeton de service pour Salesforce et les autres services). Un corps peut être forgé.
- **`allow_automated_email_verification` est figé à `false`.** L'agent peut détecter un e-mail de vérification dans la boîte Workspace de la marque et prévenir un opérateur. Le code est toujours saisi par un humain via `verify-email` (audité par `submitted_by`, 5 essais au plus). Aucune résolution de 2FA ni de CAPTCHA.
- **`provision` ne crée pas de compte social.** L'endpoint rattache une Page ou un compte IG existant via le flux OAuth officiel de Meta, approuvé par un humain.
- **Le routage Salesforce vient de la config de la marque**, versionnée dans Git. Un job peut fournir `campaign_id` et `lead_source`, mais pas changer le Flow ni le champ marque. Cela empêche d'envoyer des leads dans le pipeline d'une autre marque.
- **Le préfixe R2 est imposé par le serveur :** `{brand_id}/{job_id}/...`.
- **`compliance_strict_mode` implique `require_human_approval`.** C'est vérifié par le schéma.
- **Dérogation (`override`) sur `resume` :** il faut le scope `jobs:override`, un motif et un humain identifié. Tout est tracé dans l'audit.

## 3. Contraintes des plateformes à intégrer (à vérifier avant l'implémentation)

- **Instagram n'a pas de planification native via l'API.** Le contrat renvoie un `external_container_id` dès la planification, à J-3. Or les conteneurs média IG expirent (24 h selon la doc Meta, à revérifier). Décision : le conteneur est créé par notre scheduler (Cloudflare Queues / Cron) juste avant l'heure de publication. Le champ est donc absent tant que le canal est `SCHEDULED`.
- **Quota de publication IG par compte sur 24 h** (endpoint `content_publishing_limit`). À contrôler avant d'accepter un job.
- **Planification native Facebook** (`scheduled_publish_time`) : fenêtre minimale et maximale imposée par Meta (environ 10 minutes à 30 jours, à vérifier). Hors fenêtre → `422 SCHEDULE_OUT_OF_RANGE`, ou planification par notre scheduler.
- **Ratios IG** : de 4:5 à 1.91:1 pour le feed, 9:16 pour Reels et Stories.
- **Santé et pharmacie (Pharmacie Privee)** : les politiques publicitaires Meta et Google sur les produits pharmaceutiques peuvent interdire certains contenus, même organiques. Elles dépendent des pays visés et du type de produit.
- **YouTube** (canal cœur, phase 1). Points à vérifier avant d'implémenter :
  - Une vidéo envoyée par l'API depuis un projet Google Cloud non audité est forcée en **privé**. Il faut passer l'audit de conformité de l'API YouTube avant toute publication publique.
  - Le quota par défaut est d'environ 10 000 unités par jour, et un upload en coûte environ 1 600. Cela fait à peu près 6 vidéos par jour pour tout le portefeuille. C'est un argument de plus pour planifier par lots.
  - Un Short est une vidéo verticale d'environ 3 minutes au plus. Il n'y a pas d'endpoint "Short" séparé.
  - Le format `short` n'a pas de sens sans vidéo. Pour le post leadlike.fr de l'exemple A, si aucune vidéo n'est fournie ni réutilisable, le canal YouTube passe en `NEEDS_INPUT` (pas de génération vidéo prévue dans la stack).

Sources : [Instagram Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing/), [IG Container](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-container), [IG Content Publishing Limit](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit), [Pages API Posts](https://developers.facebook.com/docs/pages-api/posts).

## 4. Non défini, à spécifier

- Calcul de `brand_match_score` : jugement par un modèle, embeddings ou checklist ? Il faut aussi un seuil par marque (`min_brand_match_score`, proposé à 0,85).
- Politique de retry : nombre d'essais, backoff, et lien avec `allow_auto_retry`.
- Durée de conservation des clés d'idempotence (proposé : 24 h).
- Signature des webhooks (proposé : HMAC-SHA256 et `event_id` pour dédupliquer).
- Modèle de scopes par marque et mapping des groupes Google Workspace.
- Événements renvoyés vers Salesforce (publication, performance) : objets cibles (`CampaignMember` ? un objet personnalisé `Social_Post__c` ?).

## 5. Points métier ouverts (marques en `status: draft` tant que non tranchés)

- **HalomotPaz** : histoires du soir pour enfants, en français (d'après `halomot-paz/README.md`). Pas de site web (décidé). Restent à fournir : la palette, la vraie `voice_id` ElevenLabs et le fuseau de publication. Le moteur `halomot-paz/` existant (YouTube, Facebook, Instagram, Telegram, flux RSS) publie déjà cette marque : ToodSuite ne le remplace pas pour l'instant. Il faudra converger ensuite (même état R2, mêmes garde-fous anti-doublons). Telegram n'est pas dans l'ordre de déploiement : à décider.
- **Pharmacie Privee** : pays ciblés, parapharmacie et bien-être seulement ou produits réglementés, mentions légales obligatoires.
- **jerusalaime** : domaine personnalisé éventuel.
- **leadlike.co.il, metaktech.co.il, webschool.org.il** : direction artistique et palette (j'ai proposé des valeurs provisoires).

## 6. Coût et protection de l'architecte

- **`CostPolicy` par job :** `reuse_assets_first` (vrai par défaut), `allow_paid_generation` (faux par défaut), `max_job_cost_eur`, `allow_crm_sync`.
- **`budget` par marque :** plafond mensuel en euros (0 par défaut, donc gratuit uniquement), quotas d'images Gemini et de caractères ElevenLabs, minutes SoundCloud, seuil d'alerte.
- **Dépassement prévu :** `BLOCKED_BY_GATE` avec l'action `APPROVE_SPEND`. Jamais de dépense silencieuse.
- **Rapport :** nouvelle rubrique `cost_impact` (coût estimé et réel, `within_free_tier`, assets R2 réutilisés, consommation par fournisseur et quota gratuit restant).
- **Génération :** `visual_generation.enabled` et `voice_generation.enabled` sont à `false` par défaut. Un asset R2 de la même marque est toujours préféré.
- **Salesforce :** `crm.enabled: false` sur jerusalaime et HalomotPaz.
- **Planification :** `schedule_strategy: batch` permet de rejoindre le prochain lot de la marque.
- **Tension à trancher :** `publish_now` va à l'encontre du principe "planifié d'abord". Il reste permis, mais il est soumis au même budget. On pourrait le réserver à un scope `jobs:publish_now`.
- Les chiffres des offres gratuites (10 Go-mois R2, 2 h d'upload SoundCloud) viennent de tes messages et restent à vérifier avant d'en faire des seuils dans le code.

## 7. Ordre de déploiement des canaux

- L'énumération `Platform` suit l'ordre imposé : facebook, instagram, youtube, puis soundcloud, apple_podcasts et spotify, tiktok, snapchat. L'extension `x-rollout-order` le rend lisible par une machine.
- **Plateforme pas encore activée :** `422 PLATFORM_NOT_YET_ENABLED` (action `WAIT_FOR_ROLLOUT`). Le serveur refuse d'activer une phase avant la précédente.
- **Formats réservés :** `audio_track` (SoundCloud), `podcast_episode` (Apple et Spotify via RSS), `short_vertical` (TikTok), `snap_story` et `spotlight` (Snapchat). Leurs charges utiles détaillées (métadonnées RSS, GUID, illustration) seront spécifiées à l'ouverture de chaque phase.
- **Podcasts :** le "compte" est un flux RSS (`podcast_feed_*`). La mention de voix IA est portée par `voice_generation.ai_voice_disclosure` (vrai par défaut).

## 8. Site web et publish_now

- **`has_website` et `website_url` vivent dans le profil de marque.** S'ils sont envoyés dans `target`, ils servent d'information et le profil fait foi.
- **`cta_url` :** son domaine doit appartenir à la marque, sinon `CROSS_BRAND_LINK`. Les UTM manquants sont complétés par le serveur. HalomotPaz : `null`, aucun lien.
- **URL des sites :** https://pharmacieprivee.com et https://jerusalaime.pages.dev, repris de `domain-management` (`sites/`, `docs/domain-state.md`). jerusalaime n'a pas encore de domaine personnalisé.
- **`publish_now` + `delay_seconds` (0 à 3 600) :** les portes restent actives. Pharmacie Privee passe toujours par une approbation humaine. Une marque en `draft` ne publie pas.

## 9. Connexions directes, sans intermédiaire

- **Meta :** ta propre app Meta Developer, avec la Graph API (Pages) et l'Instagram API, version épinglée (`connection.api_version`). Jetons stockés dans les secrets Cloudflare, jamais renvoyés par l'API.
- **Répartition des rôles :** les MCP officiels de Meta (`mcp.facebook.com/devtools`, `mcp.facebook.com/ads`) servent à l'administration, au diagnostic et aux publicités, en OAuth au moindre privilège et en lecture seule par défaut. La publication organique passe par un adaptateur direct Graph / Instagram API dans le Worker.
- **Serveurs MCP officiels d'un éditeur :** admis via `connection.method: official_mcp`. Aucun wrapper communautaire ni SaaS relais. Le moteur ne dépend pas d'un MCP pour publier en organique : la voie de référence reste l'API directe. La couverture des MCP officiels de Meta (Ads, outils développeur, WhatsApp) est à revérifier au moment de l'implémentation.
- **Quotas plateforme :** lus à la source (`content_publishing_limit` → `config.quota_total`) et exposés dans `Account.publishing_quota`. Ils ne sont jamais codés en dur, puisque tes messages citent 100 puis 50 publications par 24 h. Un carrousel compte pour une publication, avec 20 éléments au plus. Si le quota est épuisé : `PLATFORM_PUBLISHING_QUOTA_EXHAUSTED`, ou décalage au prochain lot. On n'attend pas le rejet de la plateforme. Le quota Instagram s'applique par compte, pas à tout le portefeuille.
- **Propriété :** `connection.app_owner` doit être l'architecte ou son entité, pour l'app Meta comme pour le projet Google Cloud.
- **Comptes professionnels uniquement :** Page Facebook, Instagram Business ou Creator. Un profil personnel est refusé au rattachement.
- **Injection de consignes :** brief, assets et webhooks sont traités comme des données. Une consigne cachée déclenche `PROMPT_INJECTION_SUSPECTED` et un gate humain.

## 10. Écart à trancher avec domain-management

`docs/PROJECT.md` (décision du 3 et du 4 décembre) décrit leadlike.fr comme une agence web, avec tutoiement et palette jaune #ffd23f, corail #ff6b57 et bleu #0072bc. Le profil de marque reprend au contraire ton exemple du 5 décembre : "acquisition de leads, ROI", vouvoiement, palette #0F172A / #2563EB. Le profil n'a pas été changé : à toi de dire laquelle fait foi.

## 11. Génération média dans le studio Claude (décision de Maxime, 5 décembre)

- Les images, l'audio et la vidéo sont produits dans le studio Claude du projet. Chaque marque utilise son brand kit (`media_studio.brand_kit_id`, ElevenLabs). Le Worker ne détient aucune clé Gemini ni ElevenLabs.
- **Flux :** le job demande `visual_generation`, `voice_generation` ou `video_generation`. Le Worker répond `NEEDS_INPUT` avec l'action `PRODUCE_MEDIA` et le plan (prompts, ratios, voix, durée). Le studio produit les médias, en réutilisant d'abord les assets R2 de la marque, puis les range sous `{brand_id}/`. Le job est relancé avec `provided_assets` (rôle `final_asset`, `generated_by`).
- **Coût :** le Worker plafonne (budget de marque, `APPROVE_SPEND`), le studio dépense. Une génération coûte des crédits ElevenLabs : elle n'est jamais lancée sans demande explicite.
- **Vidéo :** activée uniquement pour HalomotPaz (`media_studio.video_enabled`).
- **À faire :** créer un brand kit ElevenLabs par marque (palette, style, logo). Les `brand_kit_id` sont à `null` en attendant.

## 12. Offres gratuites et plan ElevenLabs (cadrage de Maxime, 5 décembre)

- **Plan ElevenLabs vérifié le 5 décembre : Starter (payant, actif).** L'usage commercial est donc autorisé. Il restait 8 296 crédits sur 39 911 ce mois-ci, avec remise à zéro le 4 janvier 2027. Le Worker porte `ELEVENLABS_PLAN = "starter"`. S'il repasse à `free`, la voix et la vidéo sont bloquées pour les marques commerciales (`ELEVENLABS_FREE_PLAN_NOT_COMMERCIAL`). Un audio produit en `free` reste refusé, même après passage au payant (`generated_by.provider_plan`).
- **Images :** Gemini par défaut (`media_studio.image_generator: gemini`), avec une clé gratuite Google AI Studio sans compte de facturation lié. Un dépassement de quota donne une erreur 429 et jamais de facture. ElevenLabs reste le secours, sur crédits.
- **Règle du studio avant chaque production :** relire le plan et les crédits ElevenLabs (`account_get_usage`), estimer le coût, et passer en `BLOCKED_BY_GATE` (`APPROVE_SPEND`) si les crédits ne couvrent pas la production ou s'il reste moins de 20 % du quota mensuel. Toute étape qui exige une carte ou une facturation s'arrête aussi au gate.
- **Ordre de préférence :** réutiliser un asset R2 de la marque, sinon Gemini gratuit, sinon ElevenLabs.
- **Statuts :** un garde-fou prime désormais sur une donnée manquante. Si les deux existent, le statut est `BLOCKED_BY_GATE`, avec toutes les actions listées dans `next_actions`.
- **Ouvert :** le studio n'a pas encore accès à une clé Gemini. Il n'y a pas de connecteur Gemini dans le projet, et la clé de `webschool-chat` est un secret Pages qu'on ne peut pas relire. Il faut choisir où la mettre.

## 13. Secrets Meta et rotation (procédure de Maxime, 5 décembre)

- Une seule app Meta Business, rattachée au portefeuille qui possède les Pages. Mode test tant que dry_run.
- Secrets nommés `<BASE>__<BRAND_ID>`, posés par l'architecte avec `wrangler secret put`, jamais dans Git. Guide : `toodsuite/docs/SECRETS.md`.
- `GET /brands/{brand_id}/connections` ajouté : présence et échéance, jamais de valeur.
- Rotation 90 jours via la variable non secrète `TOKEN_ROTATION`. Alerte à 14 jours, blocage du canal après échéance (`PLATFORM_TOKEN_EXPIRED`).
- `401 UNAUTHENTICATED` propre pour l'API ToodSuite ; `redact()` sur journaux et erreurs.
- Ouvert : passer plus tard à un utilisateur système Business Manager ; version Graph API à figer au moment des adaptateurs ; protection par jeton des Workers MCP existants (hors de ce dépôt, accord de l'architecte requis) ; vérification de `old-union-8eb4` avant suppression.

## 14. Enrichissement de contenu : cas HalomotPaz (5 décembre)

Circuit autonome dans `leadlike/halomot-paz-stories` : histoire → `scenes.json` (12 scènes) → 1 image Gemini par heure (workflow horaire) → montage 9:16 sans texte incrusté → `.srt` FR et EN séparés → envoi YouTube privé + programmation (dimanche ou mercredi 18 h, Asia/Jerusalem).

- Pas encore exécuté sur les vrais services. Secrets GitHub à créer par Maxime.
- Projet Google non audité : vidéos API forcées en privé, un clic dans Studio peut rester nécessaire.
- Histoires suivantes non automatisées.
- Secrets nommés hors convention `<BASE>__<BRAND_ID>` : convergence en attente de décision.
- Ce circuit est la référence des étapes 3, 6, 7 et 9 du pipeline d'enrichissement ToodSuite (vidéo activée pour HalomotPaz seulement).
