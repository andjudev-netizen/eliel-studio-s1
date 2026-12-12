# J1 — David (développeur gameplay) — Analyse de tâche et statut

**Planning :** Semaine 1 du 8 au 14 décembre 2026 — Eliel Poster Studio
**Jour :** J1 • Mar. 08/12 — **Responsable :** David

## Ma tâche J1 (texte du planning)

> David : Créer dépôt privé et projet UE5 Third Person léger ; vérifier ouverture et performances.
> **Preuve :** Pitch 1 page (Eliel) + projet qui s'ouvre (David)

## Checklist J1 de David

- [x] 1. Projet UE5 **Third Person, Blueprint, léger** créé : `UE5_Project/EPS_Game/` (template UE 5.9 `TP_ThirdPersonBP`, pas de C++).
- [x] 2. Réglages GPU intégré appliqués : Lumen / Ray Tracing / VSM / Nanite désactivés, DX11, ScreenPercentage 80 %, `DefaultScalability.ini` de `Templates/UE5_Config_Leger/` copié dans `Config/`.
- [x] 3. Dépôt Git privé partagé : ce dépôt (`eliel-studio-s1`), Git LFS sur les binaires UE5, sauvegarde = push effectué.
- [x] 4. Ouverture vérifiée et performances mesurées : voir `Docs/J1_VERIFICATION_TECHNIQUE.md` (157,6 s à froid / 48,4 s à chaud, 0 erreur ; FPS non mesuré en J1).
- [x] 5. Résultat consigné dans `Docs/J1_VERIFICATION_TECHNIQUE.md` (fiche technique J1 de David).

## Hors de ma tâche J1 (ne pas anticiper)

- Pitch 1 page : **Eliel** (`Docs/`)
- Références campus / objets indispensables : **Mani** (`Art_3D/`)
- Modélisation 3D, blockout détaillé, bande-son : hors responsabilité courante de David
- Déroulé 15 min, fiches PNJ, dialogue à choix : J2 → J5
- Aucun contenu massif avant validation du parcours initial (règle de démarrage du planning)

## Environnement constaté (PC de David)

AMD Ryzen 5 5500U — **AMD Radeon intégré** (2 Go) — ~16 Go RAM — UE 5.9.0 — Git 2.53.0 + Git LFS 3.7.1 — GitHub `andjudev-netizen`.
⚠️ Le planning parle de « GPU Intel intégré » : sur ce poste c'est un AMD intégré (déjà noté dans `J1_VERIFICATION_TECHNIQUE.md`).

## Structure dans ce dépôt (rappel OWNERS.md)

- `UE5_Project/EPS_Game/Content/Gameplay/` — David (+ Eliel) : systèmes, interactions, PNJ
- `UE5_Project/EPS_Game/Content/Maps/` — Mani : blockout du secteur
- `UE5_Project/EPS_Game/Content/Audio/` — Eliel : références sonores temporaires
- `Docs/` — Eliel (pitch, GDD) ; exception : fiches techniques J1 de David
- `Art_3D/` — Mani (références, plan 2D, sources Blender)
