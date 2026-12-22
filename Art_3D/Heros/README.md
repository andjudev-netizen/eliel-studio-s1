# Babi Life · Héros

Après avoir récupéré les fichiers avec Git LFS, ouvre **[Personnage.html](Personnage.html)** dans Chrome ou Edge. La visionneuse fonctionne hors ligne.

Le modèle local animé est à gauche et le modèle Tripo est à droite. Glisse pour faire tourner les deux modèles et utilise la molette pour zoomer. **Marcher** anime le modèle local. **Visage ajusté** permet de comparer la correction avec le rendu brut de Tripo.

[Modèles et sources](Personnage/README.md) · [Fiche d’origine](Personnage/Reference.png) · [Quatre vues](Personnage/Vues)

![Comparaison des deux modèles de face](Personnage/Face.jpg)

## Reconstruire la visionneuse

Depuis ce dossier, avec Node.js et Chrome installés, exécuter `npm ci`, puis `npm run build`. La commande `npm test` vérifie les modèles et les commandes hors ligne. Utiliser `npm run captures` pour renouveler les deux aperçus.
