# Zenvora — moto sportive 3D (Blender 5.3)

Modèle 3D original inspiré de l’image de référence `References/Zenvora_reference.png` :
moto sportive **noire / jaune / rouge / blanche** de marque fictive **ZENVORA**, avec
carénages anguleux, optiques LED, moteur, frein à disque, amortisseur à ressort rouge
et graphismes de série.

> **Aucun HTML.** Livrables : `Zenvora.blend`, `Zenvora.glb`, quatre rendus studio.

## Aperçu

![ZENVORA — vue héro 3/4](Rendus/Zenvora_Rendu_Hero_34.png)

| Profil droit | Détail avant |
| --- | --- |
| ![Profil droit](Rendus/Zenvora_Rendu_Profil_Droit.png) | ![Détail avant](Rendus/Zenvora_Rendu_Detail_Avant.png) |

![Vue arrière 3/4](Rendus/Zenvora_Rendu_Arriere_34.png)

## Ce qui est modélisé

| Collection | Contenu |
| --- | --- |
| `01_ROUES` | pneus à profil elliptique, sculptures par bruit procédural, jantes graphite à bâtons Y, moyeux, axes, écrous et capuchons or, liserés rouges de jante, valves |
| `02_FREINS_FOURCHE` | disque avant percé, bol et vis de disque, étrier radial or, fourche inversée avec tubes chromés et fourreaux noirs, tés, joins or, durite de frein ; bras oscillant, pivot, disques arrière, couronne, chaîne, amortisseur central à ressort hélicoïdal rouge et bagues de précharge, garde-boue arrière |
| `03_MOTEUR_CADRE` | carter, bas moteur, cylindre incliné, culasse à ailettes, cache d’allumage nervuré, carter embrayage, vis, radiateur à ailettes, durites, cadres, platines, repose-pieds, pédale de frein et sélecteur, béquille |
| `04_ECHAPPEMENT` | collecteur galbé, bride, silencieux acier, embouts chromés/noirs, bouclier aluminium brossé, insert carbone, encoches et logo Z |
| `05_CARROSSERIE` | grand carénage avant et corps arrière lissés par sections, dos de carénage, plastron de fourche |
| `06_SELLE_ARRIERE` | selle noire galbée, surpiqûres et coutures rouges, embase, poignée passager, porte-bagages aluminium, feu arrière, clignotants ambre, support et plaque |
| `07_COMMANDES` | guidon cintré, pontets, poignées caoutchouc à rainures, embouts or, commodos, maître-cylindre et bocal, leviers alu, rétroviseurs sur tiges avec glaces, saute-vent, compteur |
| `08_GRAPHISMES` | flanc jaune, lames blanches et rouges, écopes carbone, optiques LED avant et sourcils bleutés, clignotants, grands Z rouges/blancs, `ZENVORA`, `RIDE THE FUTURE` |
| `09_VISSERIE` | vis et boulons de carénage, commandes et carters |

Matériaux procéduraux : noir obsidienne verni, noir satiné, carbone, jaune candy, rouge
racing, blanc nacre, argent, chrome, aluminium brossé, acier noir, fonte moteur, or anodisé,
caoutchouc, gomme, cuir noir, surpiqûre rouge, verre fumé, LED blanche/froide, rouge de feu,
ambre.

## Dimensions et structure

- Longueur : **2,034 m** (hors tout, de la plaque arrière au bec avant).
- Largeur : **0,779 m** (rétroviseurs compris) ; hauteur : **1,284 m** (sommet des rétroviseurs).
- Empattement : **1,365 m** ; roues avant/arrière Ø 0,644 m (rayon 0,322 m), pneus 0,128 m
  à l’arrière / 0,112 m à l’avant.
- Origine au sol sous le centre de la moto ; **+X = avant**, **+Z = haut**, côté droit visible = **−Y**.
- Collection moto : **345 objets** — 302 maillages, 28 courbes, 14 textes 3D — pour
  **38 146 sommets et 34 541 polygones de base** (les modificateurs de chanfreins et
  d’épaisseur augmentent le total au rendu).
- Quatre caméras : `Cam_Hero_34`, `Cam_Profil_Droit`, `Cam_Arriere_34`, `Cam_Detail_Avant`.
- Éclairage studio : cinq grandes surfaces (clé chaude, fill froide, deux rims, toit),
  sol ardoise ciré, deux néons flous, monde bleu nuit dégradé. Transformation couleur
  **Standard**, exposition −0,95.
- La vue 3D enregistrée s’ouvre cadrée sur la moto en vue Matériau.

## Fichiers et régénération

| Fichier | Rôle |
| --- | --- |
| [`Zenvora.blend`](Zenvora.blend) | scène de production complète (moto + studio + caméras) |
| [`Zenvora.glb`](Zenvora.glb) | export statique de la moto (sans studio), ~3 Mo, modificateurs appliqués |
| [`Zenvora_reference.png`](References/Zenvora_reference.png) | image de référence fournie |
| [`construire_zenvora.py`](construire_zenvora.py) | générateur Blender complet (matériaux, géométrie, studio, GLB) |
| [`rendu_zenvora.py`](rendu_zenvora.py) | rend les quatre vues Cycles |
| [`Rendus/`](Rendus/) | quatre PNG 1600 × 1000 |

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --python construire_zenvora.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b Zenvora.blend --python rendu_zenvora.py
```

## Limites connues

- C’est une **reconstruction 3D procédurale d’après une seule image** : les volumes et
  proportions sont une interprétation fidèle à l’esprit, pas un relevé CAO exact de la moto.
- La moto est un **asset statique** : pas de squelette, pas de simulation physique, pas de
  niveaux de détail optimisés pour le jeu ; ce n’est pas encore un véhicule jouable.
- Le GLB a été exporté pour une utilisation future mais **rien n’a été importé dans Unreal**
  à cette étape.
- Le bruit de matériau est procédural à l’intérieur du `.blend` ; le GLB contient la
  géométrie et les couleurs PBR de base, pas les finitions procédurales propres à Blender.
