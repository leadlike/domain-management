# halomot-paz-core

Moteur de distribution des histoires du soir Halomot Paz (français uniquement, 12 scènes, vidéo 1080x1920).
Dépôt privé `leadlike/halomot-paz-core`. Ne génère aucune histoire : il publie les épisodes marqués `production_status: ready`.

## Principes
- **Aucun doublon** : chaque canal a un statut dans `state.json` ; un canal `published` n'est jamais relancé. L'état est réécrit (écriture atomique) puis envoyé dans R2 après chaque étape.
- **Aucun secret dans le code** : tout passe par les secrets de l'environment GitHub `production`.
- **Rien n'est « publié » sans confirmation** : YouTube passe `scheduled` puis `published` seulement quand la vidéo répond publiquement (oEmbed). Facebook : le `video_id` est enregistré avant la vérification d'encodage. Telegram part seulement quand YouTube est confirmé public.
- **Par défaut, rien n'est publié** : sans la variable `PUBLISH_ENABLED=true`, le moteur ne fait qu'un « dry-run ».

## Garanties anti-doublons
- Avant YouTube, Instagram et Telegram, le canal est réservé (`in_progress`, écrit dans R2) puis l'état partagé est relu. Si le job est coupé après la publication, le canal reste `in_progress` : **aucune relance automatique**, vérification manuelle (le moteur l'écrit dans les logs).
- Facebook : `video_id` enregistré avant la vérification, la reprise ne republie pas.
- Les exécutions du workflow sont sérialisées (`concurrency`).

## Disposition dans R2
| Clé | Contenu | Public |
|---|---|---|
| `public/fr/<id>/audio.mp3`, `teaser.mp4`, `public/feed.xml`, couverture | médias et flux RSS (servis par `worker.js`, URL sans `/public`) | oui |
| `private/state/fr/<id>.json` | état de chaque épisode | non |
| `private/stories/fr/<id>/video.mp4` | vidéo complète (envoi YouTube) | non |

Les enregistrements vocaux originaux ne vont ni dans GitHub ni dans `public/`.

## Mise en route
1. GitHub : créer l'environment `production` **sans relecteur requis**. La validation humaine a lieu une seule fois : passer la variable `PUBLISH_ENABLED` à `true` après les tests d'intégration.
2. Secrets de l'environment : `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET`, `YT_TOKEN_JSON_FR`, `FACEBOOK_PAGE_ID`, `INSTAGRAM_BUSINESS_ACCOUNT_ID`, `META_FACEBOOK_TOKEN`, `META_INSTAGRAM_TOKEN`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ID`. Adresse officielle du podcast : `halomotpaz@leadlike.fr` (valeur par défaut, surchargeable par `PODCAST_OWNER_EMAIL`).
3. Cloudflare : déployer `worker.js` avec le binding R2 `HALOMOT_BUCKET`, puis tester :
   `curl -I -H "Range: bytes=0-100" https://<media>/fr/<id>/audio.mp3` doit répondre `206`.
4. YouTube : application OAuth en mode **Production** (sinon le jeton expire en 7 jours) et audit de l'API demandé (sinon les vidéos restent privées).

## Test avec une vidéo privée (avant toute publication réelle)
1. Dépose `private/state/fr/test.json` avec `"test_mode": true` (modèle : `state.example.json`) et la vidéo dans `private/stories/fr/test/video.mp4`.
2. Lance le workflow à la main. Le moteur envoie **une vidéo YouTube privée**, sans programmation, et ne touche à aucun autre canal.
3. Vérifie dans YouTube Studio que la vidéo est privée, « conçue pour les enfants » et marquée « contenu synthétique ». Si l'API a refusé `containsSyntheticMedia` (erreur 400 dans `last_error`), supprime cette ligne dans `scripts/distribute.py` et préviens le propriétaire.
4. Pour passer en réel : état sans `test_mode`, variable `PUBLISH_ENABLED=true`.

## Teaser Meta
`scripts/make_teaser.sh video.mp4 teaser.mp4` (35 s, fondu, `+faststart`), à déposer sous `public/fr/<id>/teaser.mp4`, puis renseigner `teaser_mp4_url`.

## Tests
```
python -m unittest discover -s tests -v
node --test tests/worker.test.mjs
```
Les tests utilisent des données simulées, jamais les vrais comptes.
