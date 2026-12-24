# J6 — Lycée Moderne 3D et son quartier modeste

**Date :** 24/12/2026  
**Demande :** partir de l'image de référence « Entrée du lycée moderne sur chemin poussiéreux »
et produire une **vraie scène 3D Blender**, réaliste, avec des maisons voisines dans le même
esprit, puis l'intégrer dans un quartier de la carte Unreal.  
**Livrable :** dossier [`Art_3D/Cocody/Lycee_Moderne`](../Art_3D/Cocody/Lycee_Moderne/README.md)
— **aucun fichier HTML n'a été créé pour cette tâche**.

## 1. Ce qui a été modélisé

La scène est construite par [`construire_lycee.py`](../Art_3D/Cocody/Lycee_Moderne/construire_lycee.py)
(Blender 5.3.1, rendu Cycles) et comporte six maillages de quartier + deux textes convertis en mesh :

- **Portail** : deux piliers rouges à chapiteaux, murs d'enceinte crème à plinthe ciment,
  enseigne bleu marine `LYCÉE MODERNE`, deux grands vantaux verts à cadre et renforts,
  gonds, poignées, verrou, portillon piéton à deux battants ouverts sur la cour,
  devise manuscrite « Savoir · Réussir · Bâtir son avenir », paraphe rouge, affiches.
- **Bâtiment scolaire** : barre crème à **deux niveaux** dans l'axe de la cour,
  galeries couvertes à colonnes, balustrades en ciment, fenêtres à persiennes ou
  barreaux/vitres sombres, double porte bois centrale, toiture-terrasse, cage
  d'escalier et deux réservoirs d'eau, gouttières et descentes.
- **Cour** : allée bétonnée centrale, bordures, deux pelouses, bancs, deux mâts et
  drapeau ivoirien, grands arbres tropicaux, buissons, herbes folles.
- **Six maisons modestes** encadrant le lycée : parpaings ocre / gris / rose / bleu / vert,
  toits de tôle ondulée grise ou rouillée à deux pans, pignons, débords, portes et volets
  délavés, perrons, murets bas, tas de parpaings.
- **Vie de rue** : poteaux EDF en bois, isolateurs, câbles, ligne à linge colorée,
  bidons d'eau, pneu usé, flaques d'eau boueuse, cailloux, emballages, gravats et
  ordures contre le mur, affiches déchirées sur la façade.
- **Matériaux** : plâtres et parpaings teintés, tôles grise/rouille, bois, verre sombre,
  métal, feuillages double-face, tissus, plastiques, latérite et eau boueuse ; textures
  procédurales PBR générées par `generer_textures_lycee.py`, plus textures J4 et HDR de ciel.

Emprise : **71 m × 50 m** ; origine locale au centre du portail, façade vers −Y ;
hauteur maximale 10,44 m. Le `.blend` pèse ~25 Mo, le GLB ~34 Mo (textures incluses).
Quatre aperçus Cycles 1280 × 768 sont dans
[`Rendus/`](../Art_3D/Cocody/Lycee_Moderne/Rendus/), dont :

![Portail du lycée — rendu Cycles](../Art_3D/Cocody/Lycee_Moderne/Rendus/Rendu_Portail_Lycee_Moderne.png)

![Cour et bâtiment — rendu Cycles](../Art_3D/Cocody/Lycee_Moderne/Rendus/Rendu_Cour_Batiment.png)

## 2. Intégration dans Unreal 5.9

L'ancien candidat d'emplacement au sud-est (x ≈ 137…209 m, y ≈ −195…−145 m dans le
repère Blender) a été **abandonné avant la pose** : les relevés de hauteur Unreal y
donnaient −65 cm sur une grande partie de la parcelle (lit de la lagune), avec seulement
la moitié est à +7 cm. Le lycée a été déplacé sur un terrain réellement plat et libre,
vérifié par une grille de lancers de rayons Unreal.

| Élément | Valeur |
| --- | --- |
| Assets | `/Game/Environment/Lycee/SM_Lycee` et `/Game/Environment/Lycee/SM_ArbresLycee` (+ matériaux et textures du dossier) |
| Carte | `/Game/Maps/Cocody` → `UE5_Project/EPS_Game/Content/Maps/Cocody.umap` |
| Acteurs | `LyceeModerne_Quartier`, `LyceeModerne_Arbres` (dossier `Environnement/LyceeModerne`) |
| Position | **X = −14 837,5 cm ; Y = 2 000 cm ; Z = 6,8 cm** |
| Rotation | lacet **90°** (la façade regarde vers **+X**, la rue à l'est) |
| Échelle | **0,95** sur X/Y/Z |
| Emprise finale | x ≈ −18 875…−14 125 cm ; y ≈ −1 373…5 375 cm |
| Collision | `SM_Lycee` en **complexe comme simple** (`CTF_USE_COMPLEX_AS_SIMPLE`) ; collision désactivée sur le maillage de feuillage |

L'emprise avant pose a été contrôlée sur 7 × 6 points (sol à **6,8 cm** partout) ; les
poteaux, arbres et bâtiments existants ne sont pas traversés. Le fichier carte a été
enregistré après la pose.

![Vue aérienne du lycée dans Cocody — capture Unreal](Images/J6_Unreal_Lycee_Quartier.png)

### Contrôle en PIE

- Le héros `BP_Heros_C` a été téléporté devant le portail, à
  **(−14 440 ; 2 000 ; 114,2) cm**, face au portail (lacet 180°).
- Le sol devant le portail est à ~9 cm (le point de trace tombait sur un caillou du
  terre-plein) ; le personnage tient debout à ~92 cm au-dessus, sans traverser le sol.
- Un test de capsule (rayon 35 cm, demi-hauteur 88 cm) sur **15 m**, de y = 1 300 à
  y = 2 800 cm à travers la bande de terre devant le portail, ne rencontre aucun blocage.
- En simulant l'appui en avant pendant 2 s, le héros passe de **y = 2 000 à y = 2 352,5 cm**
  (≈ 3,5 m parcourus) avec **z constant à 101,3 cm** : il marche bien devant le portail.
- La capture ci-dessous est prise dans la session PIE, avec le héros devant le portail.

![Test PIE : le héros devant le portail du lycée](Images/J6_Unreal_Lycee_PIE.png)

## 3. Limites connues et suites possibles

- Le quartier est inséré en lisière d'un secteur **mixte** : les six maisons modestes
  du lot et les maisons basses existantes côtoient aussi quelques immeubles plus récents.
  Le terrain libre le plus adapté de la carte actuelle était à cet endroit ; il n'y avait
  pas de parcelle plate de 71 × 50 m au cœur du quartier le plus dense.
- Un terre-plein herbeux d'environ **16 m** sépare la bande de latérite du lycée de la rue :
  le portail est accessible à pied depuis la rue, mais un chemin de latérite continu ou un
  trottoir serait un plus pour la continuité visuelle.
- Les deux acteurs sont statiques et décoratifs : **aucun script de portail, de portillon
  ou de PNJ** n'a été branché dans cette passe. Le portillon est représenté ouvert dans le
  mesh, mais le maillage de collision reste celui du quartier.
- Les arbres n'ont pas de collision (on peut passer à travers les troncs) ; les collisions
  complexes du lycée couvrent les murs, le sol, les meubles de rue et le portail fermé.
- Les grands immeubles existants à proximité restent visibles en vue aérienne ; c'est
  une limite du choix d'emplacement sur la carte actuelle, pas du modèle Blender.

## 4. Fichiers de référence

- Source Blender, GLB, textures, scripts et rendus : [`Art_3D/Cocody/Lycee_Moderne`](../Art_3D/Cocody/Lycee_Moderne/README.md)
- Assets Unreal : `UE5_Project/EPS_Game/Content/Environment/Lycee/`
- Carte : `UE5_Project/EPS_Game/Content/Maps/Cocody.umap`
- Captures de contrôle : `Docs/Images/J6_Unreal_Lycee_Quartier.png`,
  `Docs/Images/J6_Unreal_Lycee_PIE.png`
