# Identité visuelle ToodSuite

ToodSuite a sa propre identité, distincte des 7 marques qu'il diffuse (en particulier de la palette
ardoise et bleu proposée pour leadlike.fr). Proposition du 5 décembre 2026, à valider par l'architecte.

## Direction

- **Idée :** un noyau qui reçoit un contenu et le diffuse vers des canaux, sans mélange. Motif : un disque
  sombre central, des routes courbes violettes, des tuiles arrondies pour les canaux, des points menthe
  pour « publié ».
- **Style :** illustration plate et géométrique, traits de 3 px, coins très arrondis (12 à 16 px),
  aplats sans dégradé ni ombre, beaucoup d'espace négatif.
- **Ton :** calme, précis, technique sans jargon. Vouvoiement sur le site.
- **À éviter :** logos des plateformes, personnes réalistes, robots et cerveaux « IA », néons, dégradés
  arc-en-ciel, texte incrusté dans les images, filigranes.

## Palette

| Rôle | Couleur |
|---|---|
| Encre (texte, noyau) | `#161427` |
| Texte secondaire | `#4B4862` |
| Violet ToodSuite (accent, routes) | `#5B3DF5` |
| Menthe (publié, succès) | `#2DD4A7` |
| Teinte de fond des illustrations | `#EFECFF` |
| Papier (sections alternées) | `#F7F6F2` |
| Filets | `#E6E3DA` |

Typographie : police système (`system-ui`), titres en 600 à 700, interlettrage légèrement serré.

## Visuels du site (version actuelle)

Les quatre visuels de `sites/toodsuite.com/assets/` sont des SVG dessinés à la main dans cette palette :
zéro crédit, poids de quelques Ko, nets à toutes les tailles. Ils peuvent être remplacés plus tard par
des images générées avec le prompt ci-dessous.

| Fichier | Section | Format |
|---|---|---|
| `hero.svg` | Accueil | 4:3 (560 × 420) |
| `channels.svg` | Diffusion multi-réseaux | 9:2 (720 × 160) |
| `download.svg` | Télécharger le code | 9:5 (360 × 200) |
| `signup.svg` | S'inscrire | 9:5 (360 × 200) |

## Prompt de génération (Gemini en priorité, ElevenLabs si accord)

Règles de sobriété : réutiliser d'abord un visuel existant dans R2 (`toodsuite/site/`), une génération par
visuel, pas de variantes multiples, vérifier les crédits ElevenLabs avant (arrêt sous 20 %).

```text
Tu es le directeur visuel de ToodSuite, un moteur qui publie le contenu de plusieurs marques sur leurs réseaux sans jamais les mélanger.

Direction artistique (à respecter strictement) :
- Illustration plate et géométrique, aplats, aucun dégradé, aucune ombre portée, aucun effet 3D.
- Palette exclusive : encre #161427, violet #5B3DF5, menthe #2DD4A7, fond lavande très clair #EFECFF, blanc.
- Formes : disque central sombre, routes courbes fines, tuiles carrées aux coins très arrondis, petits points menthe.
- Beaucoup d'espace négatif ; composition aérée, lisible en petit.
- Interdits : texte, lettres, chiffres, logo, filigrane, logos de réseaux sociaux, visages, personnes réalistes, robots, cerveaux, néons.

Scène à produire : {scene}
Format : {aspect_ratio}. Espace négatif réservé : {negative_space}.

Réponds avec l'image seule.
```

| Visuel | `{scene}` | `{aspect_ratio}` | `{negative_space}` |
|---|---|---|---|
| Accueil | Un disque sombre au centre, cerclé de violet, d'où partent cinq routes courbes vers cinq tuiles blanches (une image, un cercle, un bouton lecture, des barres audio, une silhouette simplifiée) ; trois points menthe sur les routes | 4:3 | aucun |
| Diffusion multi-réseaux | Une feuille de texte stylisée à gauche, reliée à un petit disque sombre, d'où trois routes partent vers une tuile image, une tuile vidéo verticale et une tuile audio | 9:2 | aucun |
| Télécharger le code | Une fenêtre de code sombre aux lignes colorées (violet, menthe, blanc estompé), un rond menthe avec une flèche vers le bas en bas à droite | 9:5 | marge gauche |
| S'inscrire | Trois cartes en escalier, de gauche à droite : un profil, deux anneaux reliés (connexion), une carte sombre avec une coche menthe | 9:5 | aucun |
