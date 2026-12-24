# Lycée Moderne — quartier modeste (scène Blender 3D)

Scène 3D originale construite dans **Blender 5.3.1**, d'après l'image de référence
« Entrée du lycée moderne sur chemin poussiéreux » : portail rouge et crème, enseigne
bleu marine, grands vantaux vert dormant, portillon piéton à droite, devise manuscrite,
bâtiment scolaire crème à galeries, latérite et grands arbres.

> **Aucun HTML.** Le dossier contient un `.blend` de production, un `.glb` pour Unreal,
> les textures, les scripts reproductibles et les rendus Cycles.

## Contenu du quartier

| Groupe | Détail |
| --- | --- |
| `LYCEE_Portail` | murs d'enceinte crème et plinthes ciment, piliers rouges et chapiteaux, enseigne « LYCÉE MODERNE » (7,15 m × 0,70 m), deux vantaux verts, gonds et verrous, portillon piéton ouvert vers la cour, devise « Savoir · Réussir · Bâtir son avenir », paraphe rouge, affiches, plaque de rue |
| `LYCEE_Batiment` | bloc de salles de classe à deux niveaux dans l'axe : galeries couvertes sur colonnes, balustrades en ciment moulé, fenêtres à persiennes ou barreaux, portes bois, plafond de galerie, toiture-terrasse, escalier d'accès, deux réservoirs, descentes d'eau, réseaux noirs, éclairages |
| `LYCEE_Sol` | latérite compactée x 71 m × y 50 m, bande d'accès claire, cour bétonnée, bordure et caniveaux, deux pelouses délimitées |
| `LYCEE_Maisons` | **six maisons modestes** autour du lycée (3 à l'ouest et 3 à l'est), parpaings ocre, rose, bleu, vert ou gris, toits de tôle ondulée grise ou rouillée, perrons, portes délavées, fenêtres à volets/barreaux, murets bas, tas de parpaings, gouttières |
| `LYCEE_Vegetation` | cinq arbres à couronne feuillée (dont deux grands dans la cour), buissons le long des murs, touffes d'herbes folles |
| `LYCEE_Details` | poteaux bois EDF, isolateurs et câbles, ligne à linge colorée, bidons d'eau, pneu usé, bancs, deux mâts et drapeau ivoirien, flaques boueuses, cailloux, déchets et gravats, affiches déchirées |
| `LYCEE_Enseigne`, `LYCEE_Devise` | lettres et devise converties en maillages (aucune police requise à l'import) |

Matériaux : plâtres colorés, parpaings, tôles ondulées, bois, verres sombres, métaux,
feuillages double-face, tissus, plastiques, eau boueuse… Textures PBR complémentaires
(diffuse/normale/rugosité ou HDR de ciel) stockées dans `Textures/`. Le ciel HDR et les
caméras sont dans la collection `RENDU`, **non exportée** dans le GLB.

## Dimensions et repère

- Emprise au sol : **71 × 50 m** ; repère local : x ∈ [−35,5 ; +35,5], y ∈ [−7,5 ; +42,5].
- Origine locale : centre du portail, au sol ; la façade regarde vers **−Y**, l'arrière vers +Y.
- Hauteur maximale : 10,44 m (cage d'escalier en toiture) ; les deux pignons de tôle culminent à ~4,7 m.
- Les unités Blender sont des mètres ; l'export GLB est en Y-up.

## Fichiers et régénération

| Fichier | Rôle |
| --- | --- |
| [`Lycee_Moderne_Quartier.blend`](Lycee_Moderne_Quartier.blend) | source Blender complète : maillages, matériaux, textures packées, caméras, soleil et ciel |
| [`Lycee_Moderne_Quartier.glb`](Lycee_Moderne_Quartier.glb) | export autonome du quartier pour Unreal (textures incluses) |
| [`construire_lycee.py`](construire_lycee.py) | construit toute la scène depuis une scène vide, exporte le GLB et règle l'éclairage d'aperçu |
| [`generer_textures_lycee.py`](generer_textures_lycee.py) | régénère les textures procédurales (plâtres, parpaings, tôles, bois, latérite…) |
| [`rendu_lycee.py`](rendu_lycee.py) | rend les quatre aperçus Cycles depuis le `.blend` |
| [`Rendus/`](Rendus/) | 4 PNG 1280 × 768 (portail, quartier vu du ciel, rue des maisons, cour du bâtiment) |

Commandes de reproduction (depuis ce dossier) :

```powershell
python generer_textures_lycee.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --python construire_lycee.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b Lycee_Moderne_Quartier.blend --python rendu_lycee.py
```

## Import et intégration dans Unreal 5.9

- Assets : `/Game/Environment/Lycee/SM_Lycee` et `/Game/Environment/Lycee/SM_ArbresLycee`,
  matériaux et textures voisins. `SM_Lycee` est réglé en **collision complexe comme simple**.
- Carte : `/Game/Maps/Cocody` (`Cocody.umap`).
- Acteurs : `LyceeModerne_Quartier` et `LyceeModerne_Arbres`, dans le dossier
  `Environnement/LyceeModerne`.
- Transformation (même pour les deux) : position **(−14 837,5 ; 2 000 ; 6,8) cm**,
  lacet **90°**, échelle **0,95** (facteur uniforme).
- Le quartier occupe ensuite x ≈ −18 875…−14 125 cm et y ≈ −1 373…5 375 cm.
  À 90°, la façade regarde vers **+X** (la rue à l'est du terrain), et le sol
  du quartier est à la cote locale 6,8 cm. L'emprise a été vérifiée libre et plate
  par lancers de rayons avant la pose. La zone laisse un terre-plein d'environ 16 m
  entre la bande de latérite et la rue.

Le détail des contrôles, les captures PIE et les limites connues sont dans
[`Docs/J6_Lycee_Moderne.md`](../../../Docs/J6_Lycee_Moderne.md).
