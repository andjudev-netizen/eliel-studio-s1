# Kôléva — carte 3D V7 (Blender 5.3)

Maquette 3D de la **nouvelle carte Kôléva**, construite à partir de l'image de référence
`References/Koleva_V7_reference.png` (1536 × 1024, fournie par l'utilisateur). La silhouette
de l'île est conservée ; elle est transformée en relief stratifié avec mer nocturne, liseré
de côte doré, titre 3D, boussole, épingle de repère et légende des mesures.

> **Aucun HTML.** Livrable Blender : `Koleva_V7.blend` + export `Koleva_V7.glb`.

> **À l'ouverture :** la vue 3D est enregistrée sur la maquette entière (vue Matériau,
> clip 200 km, distance de vue 30 km). Si le fichier était déjà ouvert dans Blender avant
> le correctif de cadrage, le recharger avec **Fichier > Rouvrir** (ou le fermer puis le
> rouvrir). Dans l'ancien état, le viewport par défaut (clip 1 km) masquait les objets
> situés à 12 km : le fichier n'était pas vide pour autant (24 objets présents).

## Aperçus

| Vue de relief | Plan V7 |
| --- | --- |
| ![Relief Kôléva](Rendus/Rendu_Koleva_V7_Relief.png) | ![Plan Kôléva](Rendus/Rendu_Koleva_V7_Plan.png) |

## Ce que contient la scène

- `Koleva_Mer` : grand plan de mer bleu nuit.
- `Koleva_Relief_00_080m` … `Koleva_Relief_07_750m` : **huit terrasses** de 80 à 750 m
  d'altitude symbolique, taillées par distance à la côte. La planche de référence sert
  de texture (rues, étiquettes, lagunes peintes, bâti).
- `Koleva_Littoral_or` : rayon/contour doré de 4,6 m de rayon qui souligne la côte.
- `Koleva_Titre`, `Koleva_SousTitre`, `Koleva_PiedDeCarte` : textes 3D extrudés
  (`KÔLÉVA`, `CARTE DE L'ÎLE / 07`, mesures).
- `Koleva_Boussole_N`, `Koleva_Boussole_N_lettre`, `Koleva_Boussole_trait` : boussole nord.
- `Koleva_Pin_tete`, `Koleva_Pin_pointe`, `Koleva_Pin_anneau_1/2` : épingle dorée au
  même point que le repère de la référence (pixels ≈ 904 ; 337).
- `Cam_Hero_Relief` (vue 3/4 plongeante) et `Cam_Plan_V7` (plan à la verticale),
  soleil, contre-jour, monde sombre et réglages Cycles.

## Dimensions et échelle provisoire

| Mesure | Valeur |
| --- | --- |
| Image source | 1536 × 1024 px |
| Emprise de la silhouette | 1501 × 894 px |
| **Échelle de travail** | **1 px = 8 m** (provisoire, à valider) |
| Emprise | **12 008 × 7 152 m** (~12,0 × 7,2 km) |
| Surface de terres (masque rempli) | **49,25 km²** |
| Longueur de côte (contour simplifié) | **74,9 km** |
| Relief | 8 terrasses : **80 / 125 / 180 / 250 / 340 / 450 / 580 / 750 m** |

La surface est calculée sur le masque de terre (trous d'étiquettes comblés) ; la côte est
une mesure du contour simplifié. **Les altitudes sont une interprétation artistique par
distance à la côte**, pas des altitudes réelles : le fichier ne contient pas de MNT.

## Fichiers et reproductibilité

| Fichier | Rôle |
| --- | --- |
| [`Koleva_V7.blend`](Koleva_V7.blend) | scène de production complète (relief, décor, caméras, lumières) |
| [`Koleva_V7.glb`](Koleva_V7.glb) | export de la maquette seule (sans caméras/lumières), textures incluses |
| [`Koleva_V7_reference.png`](References/Koleva_V7_reference.png) | image source V7 |
| [`Koleva_V7_masque.png`](References/Koleva_V7_masque.png) | masque de terre plein utilisé pour la géométrie |
| [`carte_koleva_contours.json`](carte_koleva_contours.json) | contours simplifiés des 8 niveaux (en pixels) |
| [`carte_koleva_mesures.json`](carte_koleva_mesures.json) | mesures extraites |
| [`extraire_carte_koleva.py`](extraire_carte_koleva.py) | extrait la silhouette, le champ de distance et les terrasses (Python + OpenCV) |
| [`construire_koleva.py`](construire_koleva.py) | construit toute la scène Blender, règle les caméras et exporte le GLB |
| [`rendu_koleva.py`](rendu_koleva.py) | rend les deux vues Cycles 1920 × 1280 |

```powershell
python extraire_carte_koleva.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --python construire_koleva.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b Koleva_V7.blend --python rendu_koleva.py
```

Pour changer d'échelle : modifier `PX_TO_M` dans `extraire_carte_koleva.py` (il est aussi
écrit dans la légende de `construire_koleva.py` et la propriété de scène
`koleva_echelle_provisoire`). À 1 px = 5 m on obtiendrait 7 505 × 4 470 m et 19,24 km² :
l'échelle doit être arrêtée avant toute intégration Unreal.

## Limites connues

- **Ne sont pas des volumes 3D** : les immeubles, rues et îlots de la carte sont la
  texture de la planche de référence ; seuls la terre, le relief, la côte, les titres et
  les repères sont des maillages/objets 3D. C'est une carte de référence (échelle et
  lecture), pas un quartier jouable.
- Les étiquettes et le réseau viaire de la référence peuvent être coupés visuellement par
  les marches de relief en vue rasante. La vue **Plan V7** reste la plus lisible.
- Toponymes de l'image : **YAKORA, KODIA, BASSARA, ASSINA** s'ajoutent aux noms
  de la liste des dix communes (Cocody, Plateau, Yopougon, Abobo, Adjamé, Attécoubé,
  Treichville, Marcory, Koumassi, Port-Bouët). Le modèle V7 a conservé les libellés
  exacts de l'image ; il faudra arbitrer les noms et les limites administratives en V8.
- Aucun point d'intérêt de la V8 (hôpitaux, commissariats, maquis, etc.) n'est encore posé.
- **Pas encore importé dans Unreal** : cette passe est le modèle Blender V7. L'export GLB
  est prêt pour une intégration ultérieure (projet UE 5.9 ici ; la cible annoncée est 5.6).
- Le relief et les niveaux sont un parti pris esthétique, pas une donnée géographique.
