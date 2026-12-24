# J7 — Kôléva V7 : nouvelle carte de référence modélisée en 3D

**Date :** 24/12/2026

**Objet :** transformer la nouvelle carte fournie « KÔLÉVA — CARTE DE L'ÎLE / 07 » en
maquette Blender 3D, conserver exactement sa silhouette et préparer la V8 (points d'intérêt).

**Dossier :** [`Art_3D/Koleva`](../Art_3D/Koleva/README.md)

**Aucun HTML n'a été créé.**

## 1. Résultat

Deux vues Cycles 1920 × 1280 sont produites :

![Relief Kôléva V7](../Art_3D/Koleva/Rendus/Rendu_Koleva_V7_Relief.png)

![Plan Kôléva V7](../Art_3D/Koleva/Rendus/Rendu_Koleva_V7_Plan.png)

Le modèle Blender contient :

- **la mer** et une île principale + liaison vers la presqu'île d'Assina ;
- **8 terrasses de relief** — 80, 125, 180, 250, 340, 450, 580 et 750 m — obtenues par
  distance à la côte (Gaussian + distance transform) et empilées : la silhouette extérieure
  provient du plus grand composant clair de l'image de référence ;
- la **planche V7 d'origine** (rues, blocs, étiquettes, lagunes peintes) comme texture de
  surface, donc les rues et libellés de référence restent exactement alignés ;
- un **liseré de côte doré**, le titre `KÔLÉVA`, le sous-titre `CARTE DE L'ÎLE / 07`,
  une boussole nord et une épingle de repère dorée au même pixel que l'épingle jaune de
  l'image (≈ 904 ; 337) ;
- deux caméras : `Cam_Hero_Relief` (3/4 plongeante) et `Cam_Plan_V7` (plan top-down).

## 2. Mesures et échelle — à valider avant Unreal

| Élément | Valeur |
| --- | --- |
| Référence | 1536 × 1024 px |
| Silhouette la plus large | 1501 × 894 px |
| Échelle de travail retenue | **1 px = 8 m** |
| Emprise | **12,008 × 7,152 km** |
| Surface des terres | **49,25 km²** |
| Longueur de côte | **≈ 74,9 km** |
| Altitudes | **symboliques**, 80 m à 750 m (aucun MNT réel) |

Ces nombres sont extraits par [`extraire_carte_koleva.py`](../Art_3D/Koleva/extraire_carte_koleva.py)
et écrits dans `carte_koleva_mesures.json` et les propriétés personnalisées de la scène.
**L'échelle de 1 px = 8 m est provisoire** : à 1 px = 5 m on aurait 7,5 × 4,5 km et
19,24 km². Il faut la fixer avec les distances de jeu avant toute intégration.

## 3. Recherche internet — les dix communes et la V8

La carte fournie est une île fictive, mais ses dix communes reprennent les noms et les
fonctions dominantes des communes d'Abidjan. La recherche confirme la table proposée,
avec quelques nuances à exploiter :

| Commune | Fonction réelle dominante | Piste POI V8 |
| --- | --- | --- |
| **Cocody** | Université Félix-Houphouët-Boigny, grandes écoles, ambassades, résidences aisées ([ALO](https://www.alo-immobilier.fr/abidjan-location-appartement-pour-etudiants-logements-proches-des-universites/)) | Université, cité U, lycée, bibliothèque |
| **Plateau** | Centre des affaires, de l'administration et de la politique, presqu'île entre les lagunes ([portail officiel](https://mesrs.gouv.ci/index2.php?num=10&page=com)) | Ministère, banque, tribunal, commissariat central |
| **Yopougon** | Commune la plus peuplée (~1,57 M en 2021), maquis, night-clubs, bars et concerts ([document PARU](https://salubrite.gouv.ci/wp-content/uploads/2025/04/PARU_Addendum-PAR-Yopougon-Vers-Revisee.pdf), [ministère du Tourisme](https://tourisme.gouv.ci/accueil/actualites/tourisme-et-loisirs-fete-de-lindependance-an-66-ma-sublime-cote-divoire-en-fete-yopougon-sillumine-avant-le-grand-le-7-aout/282)) | Maquis, discothèque, stade, gare populaire |
| **Abobo** | Transport et sept branches artisanales (bois, métal…), commerce populaire ([UN-Habitat](https://unhabitat.org/sites/default/files/download-manager-files/Cote%20d%20Ivoirie%20-%20Abobo.pdf)) | Gare routière, atelier bois/métal, centre artisanal |
| **Adjamé** | Grand pôle de commerce et de marchés, Forum des marchés, nombreuses gares | Forum, gare, marché de tissus |
| **Attécoubé** | Habitat sur pentes et ravines, quartiers précaires, forte exposition à l'érosion et aux inondations ([Mongabay](https://fr.mongabay.com/2026/07/cote-divoire-les-degats-des-inondations-relancent-les-appels-a-mieux-prevenir-les-catastrophes-climatiques/)) | Belvédère, dispensaire, passerelle |
| **Treichville** | Port, industrie et pôle culturel (Palais de la Culture Bernard Dadié) ([Abidjan.net](https://news.abidjan.net/chronologie/2537-masa-2026-un-demarrage-explosif-entre-tradition-et-modernite)) | Port, marché, Palais de la Culture |
| **Marcory** | Zone 4 : restaurants, bars, vie nocturne ; zones commerciales et résidentielles ([guide OpenShores](https://www.openshores.co/blog/cote-divoire/abidjan-marcory/vivre-guide-complet)) | Restaurant de Zone 4, centre commercial, hôtel |
| **Koumassi** | Partie sud : habitat à l'ouest, zone industrielle à l'est ; centres commerciaux ([monographie](https://geo.mab-ci.com/sigadt/etudes_mono/2015/PEMEDCI_DA%20ABIDJAN_1.%20Rapport%20de%20monographie_VDEF.pdf)) | Usine, garage, marché de quartier |
| **Port-Bouët** | Aéroport Félix-Houphouët-Boigny, littoral, plages de Vridi / Petit-Bassam ([Wikipédia](https://fr.wikipedia.org/wiki/Port-Bou%C3%ABt), [Tourisme CI](https://cotedivoireletour.com/decouvertes/destinations/plages-secretes-abidjan/)) | Aéroport, plage, port de pêche |

**Lecture pour la V8 :** conserver la silhouette et une fonction dominante par commune,
mais ajouter une fonction secondaire (Cocody université + résidences, Plateau affaires +
administration, Yopougon populaire + loisirs, Abobo transport + artisanat, Koumassi
industrie + habitat…). Les points d'intérêt proposés ne sont **pas encore posés** sur le
modèle : ils seront une collection séparée pour préserver la carte V7.

### Point à trancher : les toponymes

L'image de référence porte des noms supplémentaires : **YAKORA, KODIA, BASSARA, ASSINA**,
en plus de Cocody, Adjamé, Abobo, Yopougon, Attécoubé, Plateau, Marcory, Koumassi,
Treichville et Port-Bouët. Le modèle V7 a conservé ces libellés tels quels. Pour la V8, il
faut décider si ces secteurs deviennent des quartiers, des arrondissements ou sont renommés
dans la liste des dix communes. De même, l'image dit **KÔLÉVA** alors que la table dit
**KÔDIA** : à arbitrer avant de communiquer sur la carte.

## 4. Limites de la maquette

- C'est une **carte de relief de référence**, pas un quartier jouable : immeubles, îlots
  et voirie sont peints dans la texture, seuls le relief, la côte, les titres et le repère
  sont des objets 3D. Aucun bâtiment individuel n'a été extrudé.
- Les terrasses coupent parfois les étiquettes en vue rasante ; le plan top-down reste
  la vue de lecture. Les vraies lagunes intérieures restent peintes (pas de trous de
  géométrie : les petits trous d'étiquettes ont été comblés pour extraire la silhouette).
- Le relief est une interprétation par distance à la côte, pas un relevé topographique.
- **Rien n'a été importé dans Unreal** dans cette passe : le livrable est le `.blend` +
  `.glb` V7. Le projet local est en UE 5.9, alors que la table parle d'UE 5.6.
- Les points d'intérêt, les noms V8 et l'échelle définitive restent à valider.

## 5. Livrables

- [`Koleva_V7.blend`](../Art_3D/Koleva/Koleva_V7.blend) — source Blender
- [`Koleva_V7.glb`](../Art_3D/Koleva/Koleva_V7.glb) — export prêt à importer
- [`Rendu_Koleva_V7_Relief.png`](../Art_3D/Koleva/Rendus/Rendu_Koleva_V7_Relief.png)
- [`Rendu_Koleva_V7_Plan.png`](../Art_3D/Koleva/Rendus/Rendu_Koleva_V7_Plan.png)
- [`README local`](../Art_3D/Koleva/README.md) — contenu, commandes, limites
