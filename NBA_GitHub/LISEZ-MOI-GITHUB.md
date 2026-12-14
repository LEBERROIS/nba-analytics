# Actualisation automatique de l'application NBA (GitHub Actions + Pages)

Objectif : toutes les 2 heures, GitHub télécharge les matchs et les absences, reconstruit les données et publie
l'application à une adresse fixe, que tu ouvres sur le téléphone. Gratuit pour un dépôt public ou privé dans la limite du quota gratuit.

## Mise en place (une seule fois, environ 15 minutes)
1. Crée un compte sur github.com (gratuit).
2. Crée un dépôt : bouton « New repository », nom `nba-analytics`, visibilité **Private** (privé), sans fichier de départ.
3. Envoie le contenu de ce dossier dans le dépôt : sur la page du dépôt, « uploading an existing file », glisse TOUT le contenu du dossier
   (y compris le dossier caché `.github`), puis « Commit changes ».
   Si le dossier `.github` n'est pas pris par le glisser-déposer, utilise GitHub Desktop, ou « Add file > Create new file » avec le nom
   `.github/workflows/actualiser.yml` et colle le contenu du fichier.
4. Active la publication : dépôt > Settings > Pages > Source : **GitHub Actions**.
5. Lance une première fois : onglet Actions > « Actualiser et publier l'application NBA » > Run workflow.
6. Quand c'est vert (environ 5 à 10 minutes), l'adresse de l'application s'affiche dans l'étape « publier » (forme `https://TON-PSEUDO.github.io/nba-analytics/`).
   Ouvre-la sur l'iPhone, puis « Partager > Sur l'écran d'accueil ».

## À savoir (non testé de mon côté)
- NBA.com refuse parfois les connexions venant des serveurs cloud : si l'étape « Actualisation » échoue, ouvre le journal (artefact `actualisation_log`)
  et envoie-le moi. Dans ce cas, garde l'actualisation sur ton PC.
- Un dépôt privé avec GitHub Pages demande un abonnement GitHub payant ; sur le plan gratuit, Pages est réservé aux dépôts publics.
  Dépôt public = tes données et l'application sont visibles par quiconque a le lien : à toi de voir si cela te convient.
- Le rapport officiel de blessures NBA peut renvoyer 0 ligne ; les absences viennent alors d'ESPN seulement.
- Les cotes affichées restent des ESTIMATIONS.
