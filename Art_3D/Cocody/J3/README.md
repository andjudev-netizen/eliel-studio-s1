# Cocody · Jour 3 de Mani

[Explorer la maquette hors ligne](Cocody-J3.html) · [Modifier dans Blender](Cocody-J3.blend) · [Modèle GLB](Cocody-J3.glb) · [Plan source](../Cocody.png)

![Modèle du mini-secteur](Apercu.jpg)

## Parcours à examiner

Sélectionner **Arrêt nord** pour voir le départ proposé. Le passage piéton mène au porche bleu du campus. L’allée passe sous la galerie pour rejoindre la cour, à côté du terrain de sport. Le bouton **Ensemble** ou la touche **Échap** ramène à la vue générale. Les deux cylindres orange de 1,80 m servent de repères de taille.

Les volumes bleus représentent le campus, les mauves la résidence et les orange foncé le commerce. Les quatre abris sont jaunes. Le blanc correspond aux bâtiments voisins.

## Repères pour la suite

L’échelle proposée donne une emprise d’environ 449 × 349 m. Les dimensions sont ajustables. Le passage piéton nord est l’origine de la scène. Dans Blender, X va vers l’est, Y vers le nord et Z vers le haut. Les [sept repères](reperes.json) relient les coordonnées de la carte aux positions de travail en mètres.

La scène contient neuf collections, cinq caméras et 149 maillages. Modèle rouvert avec Blender 5.2.6 LTS et export GLB réimporté. Les accès et trottoirs sont indicatifs. Les collisions, les déplacements à pied et l’intégration à Unreal restent à tester au jour 4. Aucune façade ni texture finale.

## Reconstruction facultative

Le fichier Blender est éditable directement. Le script `construire.py` régénère la scène, le GLB et les repères avec Python 3.13, bpy 5.2.6 et Shapely 2.2.0. Il réécrit les fichiers générés. Conserver les modifications manuelles dans une copie distincte.

Pour refaire la visionneuse après un nouvel export GLB, exécuter `node compiler.cjs` dans ce dossier. Les dépendances Three.js et esbuild sont celles du dossier [Heros](../../Heros) après `npm ci`. La [licence Three.js](../../Heros/Jeu/LICENCE-Three.txt) y est fournie.
