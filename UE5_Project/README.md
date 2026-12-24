# Dossier `UE5_Project/` — Responsable technique : David

## Projet présent (créé en J1 — 08/12/2026)

Le projet Unreal Engine 5 **Third Person** léger est créé dans **`EPS_Game/`** :

- `EPS_Game/EPS_Game.uproject` — template UE 5.9 `TP_ThirdPersonBP` (Blueprint, pas de C++), plugin `EnhancedInput` déclaré.
- `EPS_Game/Config/` — réglages légers GPU intégré appliqués (`DefaultEngine.ini` : Lumen/VSM/RayTracing/Nanite désactivés, DX11, ScreenPercentage 80 % ; `DefaultScalability.ini` copié depuis `../Templates/UE5_Config_Leger/`).
- `EPS_Game/Content/Gameplay/` — **David** : personnage, caméra, interactions, PNJ (dès J2/J3).
- `EPS_Game/Content/Maps/` — **Mani** : niveaux blockout, volumes bâtiments, trottoirs, éclairage optimisé (dès J3).
- `EPS_Game/Content/Audio/` — **Eliel** : références sonores temporaires (J5).
- `EPS_Game/Content/ThirdPerson/`, `Characters/`, `Input/`, `LevelPrototyping/` — contenu du template, **ne pas déplacer** (les Blueprints y réfèrent par chemin `/Game/...`).

## Ouvrir le projet

1. Installer **Git LFS** (https://git-lfs.github.com) puis `git lfs install` — obligatoire avant le premier `git pull` (assets template ≈ 129 Mo).
2. Ouvrir `EPS_Game/EPS_Game.uproject` avec **Unreal Engine 5.9**.
3. Vérifier l'ouverture : voir `../Docs/J1_VERIFICATION_TECHNIQUE.md` (test réussi le 08/12/2026 : 0 erreur Blueprint, 0 erreur de chargement).

## Recréer le projet from scratch (si besoin)

1. Depuis l'Unreal Project Browser : **Games > Third Person** (Blueprint), décocher **Starter Content** et **Raytracing**.
2. Enregistrer dans un sous-dossier de `UE5_Project/`.
3. Appliquer les fichiers de `../Templates/UE5_Config_Leger/` dans `Config/`.
4. Vérifier l'ouverture et noter les mesures dans `../Docs/J1_VERIFICATION_TECHNIQUE.md`.

## Commandes du héros (version locale du 24/12/2026)

- `Z Q S D` : se déplacer ; souris : regarder
- `Shift` maintenu : courir (510 cm/s au sol, 560 cm/s en l'air)
- `Espace` : sauter
- `Espace` près d'un mur en l'air, ou `Shift` maintenu en l'air près d'un mur : rebond mural
- `Échap` ou `P` : menu pause (Relations, Carte, Mission, Commandes)
- `E` / `R` : réponses au dialogue de Kader

Détail du système d'animation et du parkour : [`Docs/J6_Mouvement_Parkour.md`](../Docs/J6_Mouvement_Parkour.md).
