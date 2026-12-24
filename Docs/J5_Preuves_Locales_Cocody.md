# Preuves locales — campus Cocody, interaction Kader et éclairage léger

**Date :** 24/12/2026  
**Périmètre vérifié :** volumes/trottoirs/accès, circulation à pied, interaction PNJ locale à deux choix, scène nettoyée et éclairage GPU intégré.  
**Méthode :** inspection Python du niveau et des Blueprints dans Unreal 5.9, puis tests en Play-In-Editor (PIE).

## 1. Volumes, trottoirs et accès

La carte `/Game/Maps/Cocody` contient 33 acteurs :

| Élément | Nombre | Détail |
| --- | ---: | --- |
| Décors statiques | 10 | `SM_Voirie`, `SM_Quartier`, `SM_Campus`, `SM_Jardin`, Kader et 5 étudiants |
| Végétation instanciée | 17 groupes HISM | 2 033 instances au total, pas 2 033 acteurs séparés |
| PNJ | 1 | `BP_Kader_C` + son visuel `SM_Kader` |
| Éclairage / ciel | 4 | 1× `DirectionalLight`, 1× `SkyAtmosphere`, 1× `SkyLight`, 1× `ExponentialHeightFog` |
| Départ joueur | 1 | `PlayerStart` « Arrivée au portail » à `(0, -417, 116)` |

Toutes les maquettes de décor sont en mobilité `STATIC`. Aucun cube de test ni acteur temporaire ne reste dans la carte.

### Circulation à pied vérifiée en PIE

1. **Point de départ → Kader, sans sprint ni saut.** Le héros part de `(0, -417, 102)` et marche vers Kader. En `1,9 s`, il atteint `(132, -690, 113)` à 68 cm de Kader : le trajet passe le parvis, la grille et la marche d'accès (le centre du héros monte de `z=102` à `z=113`), puis s'arrête au contact du PNJ. Le prompt de dialogue est déjà affiché (`bPromptShown=True`). Aucune chute ni blocage.
2. **Trottoir/parvis côté est.** En marche normale vers `+X`, le héros parcourt environ 5 m de `x=0` à `x≈529` en restant en `MOVE_WALKING`, `Allure=1` (marche), à `z≈101 cm`. Il n'y a ni chute ni traversée de géométrie.
3. **Vérification complémentaire sur la maquette J4.** `node Art_3D/Cocody/J4/verifier.mjs` retourne : `Parcours libre sur 49.1 m. Grilles, mur, massif et vitrine bloquants.` Le même parcours a été suivi dans le blockout importé.

**Conclusion :** les volumes de bâtiments, les trottoirs et les accès simples sont en place dans Unreal et le parcours à pied du point de départ jusqu'à Kader est praticable.

## 2. Interaction PNJ locale à deux choix (Kader)

L'interaction est entièrement locale dans `BP_Kader` : chevauchement du joueur → messages à l'écran → lecture des touches `E` / `R` → mise à jour de `Relation_Ami` dans `BP_GameState_S1`. Aucun service IA payant, aucun appel réseau n'est utilisé pour le dialogue.

| Test | État avant | Action | État après | Réponse affichée |
| --- | --- | --- | --- | --- |
| Choix `E` | `Relation_Ami=0`, `bPromptShown=True`, `bChoixFait=False` | appui sur `E` | `Relation_Ami=1`, `bPromptShown=False`, `bChoixFait=True` | `Kader : Tiens. Lis doucement, hein. (+1)` |
| Choix `R` (nouvelle partie) | `Relation_Ami=0`, `bPromptShown=True`, `bChoixFait=False` | appui sur `R` | `Relation_Ami=-1`, `bPromptShown=False`, `bChoixFait=True` | `Kader : C’est bon, j’ai compris. (-1)` |

Le choix n'est pas rejouable après `bChoixFait=True`. Dans le test automatisé, les touches `E`/`R` n'ont été prises en compte qu'après un clic de focus dans le viewport PIE (comportement normal de l'éditeur, pas un défaut du jeu).

Captures de la démonstration :

- [Avant le choix : le prompt et les deux réponses](preuve_interaction_Kader_avant.png)
- [Après le choix R : réponse de Kader et Relation_Ami = -1](preuve_interaction_Kader_apres.png)

## 3. Nettoyage et éclairage pour GPU intégré

Le poste de test est un GPU intégré **AMD Radeon** (voir `J1_VERIFICATION_TECHNIQUE.md`) ; les mêmes réglages modestes que pour une cible Intel sont appliqués.

### Réglages de rendu actifs (`DefaultEngine.ini`)

- RHI : **DX11 / SM5** ; `r.ScreenPercentage=80`.
- **Lumen désactivé** : GI dynamique méthode 0, réflexions méthode 0, `r.Lumen.TraceMeshSDFs=0`.
- **Ray Tracing désactivé**, **Nanite désactivé**, **Virtual Shadow Maps désactivé**.
- Distance fields, occlusion ambiante et flou de mouvement désactivés ; Bloom et anti-aliasing en qualité 2.

### Éclairage de la scène

- **Une seule lumière directionnelle** (`Soleil`) : intensité 7,8, ombres activées, portée d'ombres dynamiques limitée à 4 300 cm.
- **Un ciel capturé une fois** (`Lumière du ciel`) : `real_time_capture=False`, intensité 1,1 ; pas de recapture temps réel.
- **Une seule atmosphère** et **une seule brume** (`fog_density=0.004`, `fog_height_falloff=0.2`).
- Aucune `PointLight`, `SpotLight`, `RectLight` ni aucun `PostProcessVolume` supplémentaire.
- La végétation est regroupée en **17 composants HISM** (2 033 instances) au lieu d'acteurs individuels.
- Le matériau `M_Cocody` porte bien le drapeau `used_with_instanced_static_meshes=True` ; les journaux PIE récents ne contiennent plus l'avertissement de matériau par défaut.

**Limite :** aucune mesure FPS fiable n'a été retenue dans cette passe. La PIE mesurée en arrière-plan est bridée par l'éditeur ; il reste à relever `stat fps` / `stat unit` dans une fenêtre de jeu au premier plan ou dans une build standalone.

## 4. Fichiers de référence

- `UE5_Project/EPS_Game/Content/Maps/Cocody.umap`
- `UE5_Project/EPS_Game/Content/Gameplay/Cocody/BP_Kader.uasset`
- `UE5_Project/EPS_Game/Config/DefaultEngine.ini`
- `Docs/J3_Interaction_Parler.md`, `Docs/J5_Effets_Choix_Et_Barre.md`
