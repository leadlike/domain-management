# Blog Leadlike — rédaction et diffusion quotidiennes

Site : https://leadlike.fr (dossier `sites/leadlike.fr`, déploiement automatique à chaque envoi sur `main`).
Page Facebook : https://www.facebook.com/profile.php?id=61597333074740

## Ligne éditoriale
- Public : celles et ceux qui veulent se lancer à leur compte, faire tourner des side projects, construire une première présence en ligne et ajouter un revenu à leur salaire.
- Rythme : une nouvelle idée lancée chaque jour. Ton direct, « tu », vivant, sans jargon, sans promesse miracle.
- Positionnement (à garder dans chaque article, en bas) : Leadlike ne vend rien, ne fait pas de marketing, ne trouve pas les clients, ne connecte pas au registre du commerce. « La réussite, c'est toi qui la crées. »
- Fin d'article : une question ouverte au lecteur.

## Quatre rubriques
1. **L'idée du jour & terrain** : lancements express, tests concrets, ce qui accroche ou bloque.
2. **Side projects & revenus annexes** : un complément de revenu réaliste à côté d'un emploi salarié.
3. **Première présence en ligne** : projet et cible, première page ou brief simple, pitch-test.
4. **Communauté & gestion pratique** : notes claires, échanges avec d'autres testeurs, ajuster ses offres, avancer par étapes.

## Chaîne quotidienne
1. Prendre le premier sujet non traité de `docs/blog-queue.md` (section « Sujets à écrire »).
2. Écrire l'article (600 à 900 mots, titres `h2`, une liste numérotée ou à puces quand c'est utile, question finale, notice de positionnement). Copier la structure HTML de `sites/leadlike.fr/blog/lancer-un-side-project-quand-on-est-salarie/index.html`.
3. Créer le dossier `sites/leadlike.fr/blog/<slug>/index.html` ; ajouter la carte en tête de `blog/index.html` ; ajouter l'URL dans `sitemap.xml`.
4. Générer le visuel : `python3 tools/blog/make_visual.py <slug> $'Ligne 1\nLigne 2\nLigne 3' "Sous-titre" yellow|coral` (produit `blog/img/<slug>.jpg` pour le partage et `<slug>-square.jpg` pour les réseaux). Alterner yellow et coral.
5. Envoyer sur `main` (commit « Blog : <titre> »), attendre le déploiement, vérifier que `https://leadlike.fr/blog/<slug>/` répond.
6. Publier sur Facebook et Instagram : visuel carré + résumé (3 à 4 phrases, ton « tu ») + lien de l'article + question finale. Instagram : lien dans la bio, pas de lien cliquable dans la légende.
7. Marquer le sujet comme traité dans `docs/blog-queue.md` (date, URL, canaux publiés).

## Règles
- Visuels : créés pour l'article, avec le logo Leadlike. Sinon photos libres de droits (Pexels) avec le logo dessus. Jamais de photo avec droits incertains.
- Un seul post par jour et par canal. Ne jamais republier le même article.
- Si un canal est inaccessible (compte déconnecté, Chrome fermé), le dire dans le compte rendu, sans bloquer l'article.
- Si la file est vide, ne rien inventer : reposter le prochain article déjà publié du blog qui n'a pas encore été diffusé, et signaler à Maxime qu'il faut de nouveaux sujets.
