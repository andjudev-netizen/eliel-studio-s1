# J7 — ZENVORA : moto 3D détaillée dans Blender

**Date :** 27/12/2026

**Demande :** modéliser en 3D la moto de l’image de référence « ZENVORA — Ride the Future »,
dans les moindres détails et avec une qualité de rendu supérieure.

**Livrable :** dossier [`Art_3D/Zenvora`](../Art_3D/Zenvora/README.md).
Aucun fichier HTML n’a été créé.

## 1. Résultat

![ZENVORA — vue héro 3/4](../Art_3D/Zenvora/Rendus/Zenvora_Rendu_Hero_34.png)

La moto est construite entièrement par script dans Blender 5.3.1 (sans banque d’objets
ni téléchargement de modèle) puis éclairée et rendue avec Cycles :

- carénage noir obsidienne verni, flancs jaune candy, lames blanches et rouges, grands
  logos **Z**, inscriptions **ZENVORA** et devise *Ride the Future* ;
- optiques LED avant bleutées avec cadres noirs, clignotants ambre, feu arrière rouge ;
- roues à pneus sculptés, jantes graphite à **bâtons Y**, liserés rouges, valves ;
- disque de frein avant percé, bol et vis, étrier radial or, fourche inversée à tubes
  chromés, tés de fourche, durite ;
- moteur avec carter, cylindre incliné, culasse à sept ailettes, cache d’allumage et
  carter d’embrayage nervurés, radiateur à lamelles, durites ;
- échappement complet : collecteur, silencieux acier à embouts chromé/noir, bouclier
  aluminium brossé, insert carbone, encoches et logo ;
- bras oscillant, pivot, chaîne et couronne, amortisseur central à **ressort hélicoïdal
  rouge** et bagues de précharge or ;
- selle noire galbée à **surpiqûres et coutures rouges**, embase, poignée passager,
  porte-bagages aluminium, plaque et clignotants arrière ;
- guidon cintré, poignées rainurées, embouts or, commodos, maître-cylindre, bocal,
  leviers, rétroviseurs sur tiges avec glaces, saute-vent et compteur.

## 2. Fiche technique

| Élément | Valeur |
| --- | --- |
| Dimensions hors tout | **2,034 × 0,779 × 1,284 m** (L × l × H) |
| Empattement | 1,365 m |
| Roues | rayon 0,322 m ; largeur pneus 0,128 m AR / 0,112 m AV |
| Repère | +X avant, +Z haut, côté droit visible = −Y |
| Volume de travail | 345 objets : 302 maillages, 28 courbes, 14 textes 3D |
| Géométrie de base | 38 146 sommets / 34 541 polygones, avant modificateurs |
| Caméras | `Cam_Hero_34`, `Cam_Profil_Droit`, `Cam_Arriere_34`, `Cam_Detail_Avant` |
| Éclairage | 5 surfaces studio + 2 néons, sol ardoise, monde bleu nuit |
| Transformation couleur | Standard, exposition −0,95 |
| Rendu | Cycles CPU, 1600 × 1000, 24 échantillons + débruitage |
| GLB | ~3 Mo, moto seule, modificateurs appliqués, pas le studio |

## 3. Vues de contrôle

| Profil droit | Arrière 3/4 |
| --- | --- |
| ![Profil droit](../Art_3D/Zenvora/Rendus/Zenvora_Rendu_Profil_Droit.png) | ![Arrière 3/4](../Art_3D/Zenvora/Rendus/Zenvora_Rendu_Arriere_34.png) |

![Détail avant](../Art_3D/Zenvora/Rendus/Zenvora_Rendu_Detail_Avant.png)

## 4. Commandes

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --python construire_zenvora.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b Zenvora.blend --python rendu_zenvora.py
```

Les deux scripts et l’image de référence sont dans `Art_3D/Zenvora/`. Le `.blend`
s’ouvre avec une vue Matériau déjà cadrée sur la moto.

## 5. Limites connues

- Reconstruction **procédurale d’après une seule image** : les proportions et volumes
  sont une interprétation artistique, pas un relevé CAO exact de la moto de la publicité.
- **Asset statique** : pas de rig, pas de simulation, pas de LOD jeu. Ce n’est ni un
  véhicule jouable ni un asset prêt pour la collision moteur.
- Le GLB contient la géométrie et les couleurs PBR de base ; les finitions procédurales
  propres à Blender (bruit, vernis) ne sont pas toutes exportées.
- **Aucune intégration Unreal** n’a été faite dans cette passe : livrable = Blender/GLB.
- La moto est une marque fictive : les logos ZENVORA sont recréés pour le projet.
