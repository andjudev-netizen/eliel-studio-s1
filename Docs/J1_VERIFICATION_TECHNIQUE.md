# Vérification technique J1 — David (Développeur gameplay)

**Date :** 08/12/2026 (J1) — *préparé le 12/12/2026 sur ce poste*  
**Objectif J1 :** Créer dépôt privé et projet UE5 Third Person léger ; vérifier ouverture et performances.

---

## 1. Matériel détecté sur ce poste (mesuré)

| Composant | Valeur relevée |
| --- | --- |
| CPU | AMD Ryzen 5 5500U with Radeon Graphics (6 cœurs / 12 threads) |
| RAM | 13,85 Go |
| GPU | AMD Radeon(TM) Graphics (intégré, 2 Go VRAM dédiée signalée) |
| Stockage C:\ | 134,89 Go libres sur 474,72 Go |

> **Note technique :** Ce poste utilise un GPU intégré AMD Radeon (et non Intel comme indiqué pour d'autres postes de l'équipe), mais la contrainte reste identique : **paramètres de rendu modestes, Lumen désactivé et Ray Tracing désactivé** sont obligatoires pour garder une scène fluide.

---

## 2. État des prérequis logiciels sur ce poste (relevé)

| Élément | État | Détail |
| --- | --- | --- |
| Git & Git LFS | Installé et activé | `git version 2.53.0.windows.3` (`user.name`: `ANDJUI`, `user.email`: `davidandjui@gmail.com`) + `git-lfs/3.7.1` initialisé dans ce dépôt |
| Dépôt privé GitHub (`gh`) | **Créé et poussé** | `gh version 2.106.1`, compte `andjudev-netizen`, dépôt privé : `https://github.com/andjudev-netizen/eliel-studio-s1` (`origin/main` à jour) |
| Epic Games Launcher / Unreal Engine 5 | **UE 5.9.0 installé et vérifié** | Moteur `5.9.0` (changelist 61469031) dans `C:\Program Files\Epic Games\UE_5.9` — mise à jour du relevé précédent (« UE5 en attente ») : l'ouverture du projet ci-dessous a été exécutée avec ce moteur. |

---

## 3. Résultats du test d'ouverture et performances UE5 — EXÉCUTÉ (J1, 08/12/2026)

> **Statut :** **EXÉCUTÉ ET RÉUSSI** sur ce poste (UE 5.9.0). Preuve : ouverture unattended du projet, monde chargé, log sans erreur critique.
> Le FPS en Play-In-Editor reste **non mesuré** : ne pas déclarer de FPS tant que la mesure réelle n'a pas été relevée dans l'éditeur (prévue J6, séquence jouable).

- **Version exacte d'UE5 utilisée :** UE **5.9.0** (changelist 61469031, `C:\Program Files\Epic Games\UE_5.9`)
- **Nom du projet `.uproject` :** `UE5_Project/EPS_Game/EPS_Game.uproject` — template `TP_ThirdPersonBP` (Third Person, Blueprint, sans C++)
- **Réglages appliqués :** Lumen OFF (GI + réflexions) / Ray Tracing OFF / Virtual Shadow Maps OFF / Nanite OFF / DX11-SM5 / ScreenPercentage 80 % / `DefaultScalability.ini` de `Templates/UE5_Config_Leger/` copié dans `Config/`
- **Ouverture du projet sans erreur critique :** `[x] Oui` — script de vérification Python : `EPS_J1_OPEN_OK` + `EPS_J1_WORLD_OK loaded=True` ; **0 erreur Blueprint, 0 erreur de chargement de paquet** dans `Saved/Logs/EPS_Game.log` ; code retour 0
- **Temps de chargement initial (compilation shaders incluse) :** **157,6 s** au 1er lancement à froid ; **48,4 s** au 2e lancement (cache chaud) — mesurés en ouverture unattended (`UnrealEditor-Cmd`), ce sont des temps d'ouverture éditeur, pas des FPS
- **FPS mesuré en Play-In-Editor (`stat fps` / `stat unit`) :** **non mesuré en J1** — à relever en conditions réelles d'éditeur (J6). Aucun FPS n'est promis.
- **Stabilité observée :** stable aux deux ouvertures (pas de crash ni freeze pendant le test unattended). Limite connue : GPU AMD Radeon intégré 2 Go — garder les réglages modestes.
- **Adaptations effectuées :** packs partagés du template copiés aux bons chemins (`Content/Characters/`, `Content/Input/`, `Content/LevelPrototyping/` — à la racine de `Content/`, les dépendances `SM_Cube`/`ABP_Unarmed`/`IA_Jump` sont introuvables) ; plugin `EnhancedInput` déclaré dans le `.uproject`. Détail complet : `Docs/J1_David_Analyse.md`.

### Preuve J1 (planning)

- [x] Dépôt privé partagé : `https://github.com/andjudev-netizen/eliel-studio-s1` (ce dépôt, poussé)
- [x] Projet UE5 Third Person léger : `UE5_Project/EPS_Game/`
- [x] Ouverture vérifiée ci-dessus (cette fiche)
- [ ] Pitch 1 page : **Eliel** — à déposer dans `Docs/` (preuve J1 des autres membres)
