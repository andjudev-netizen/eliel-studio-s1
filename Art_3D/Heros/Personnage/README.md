# Le personnage principal de Babi Life

[Ouvrir la comparaison 3D](../Personnage.html) · [Voir la fiche originale](Reference.png)

## Comparer

Passe de **Face** à **Profil**, puis à **Dos** pour vérifier la silhouette. **Visage** rapproche les deux caméras. Fais glisser la souris pour vérifier les tempes, la ligne de cheveux et le menton. La molette règle la distance. Les deux modèles sont présentés à 1,80 m dans la visionneuse.

Le bouton **Visage ajusté** applique sur le modèle Tripo les traits de la [vue de face](Vues/01-face.png). Désactive-le pour voir les textures brutes. Cette correction est propre à la visionneuse. Elle ne modifie aucun des deux fichiers GLB de Tripo.

## Fichiers de travail

- [Heros.glb](Heros.glb) est la version locale du prototype. Elle a un squelette de 17 os et deux animations, Repos et Marche. Le visage ne possède pas encore de commandes d’expression.
- [Heros-Tripo.glb](Heros-Tripo.glb) est la sortie originale de Tripo H3.1 via Higgsfield. Elle sert à la comparaison visuelle.
- [Heros-Tripo-Leger.glb](Heros-Tripo-Leger.glb) est la copie utilisée par la visionneuse. Elle conserve les trois textures et passe de 1 495 736 à 120 000 triangles. Le modèle est orienté vers +Z et mesure 1,80 m. Pour le reconstruire à partir de l’original après installation des dépendances du projet, lancer `node Personnage/Sources/alleger.mjs`.
- [Vues](Vues) contient les quatre images préparées à partir de la fiche pour la reconstruction, dans l’ordre face, côté gauche, dos, côté droit. La pose dégage les mains pour faciliter leur séparation du pantalon. Les profils et les mains sont des interprétations de la fiche.
- [Sources](Sources) permet de reconstruire le premier modèle hors ligne. Avec Python et NumPy, lancer `python Personnage/Sources/construire.py` depuis Art_3D/Heros. Cette commande réécrit Heros.glb. La commande `npm run build` met ensuite à jour la visionneuse Personnage.html.

## Origine du modèle local

La fiche fournie pour le jeu détermine les proportions, la tenue et les textures du visage et du t-shirt. Les vêtements, les accessoires et la coiffure sont construits dans le script. Le fichier anatomie.npz contient les extraits nécessaires à la tête, au cou, aux bras et aux mains, ainsi que quatre repères articulaires issus des données MakeHuman (CC0).

Sources MakeHuman utilisées pour ces extraits · [Géométrie](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj) · [Morphologie](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/targets/macrodetails/african-male-young.target) · [Repères](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/rigs/default.mhskel)
