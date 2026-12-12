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
| GitHub CLI (`gh`) | **Installé** | `gh version 2.106.1` installé (`C:\Program Files\GitHub CLI\gh.exe`) — authentification GitHub (`gh auth login`) requise pour créer le dépôt privé |
| Epic Games Launcher / Unreal Engine 5 | **Installeur présent, non installé** | Aucun exécutable UE5 installé actuellement (anciens caches `4.13`, `4.27`, `5.1`, `5.2` présents dans `AppData\Local\UnrealEngine`). L'installeur `C:\Users\andju\Downloads\EpicGamesLauncherSetup-UnrealEngine.exe` (204,69 Mo) est déjà téléchargé. |

---

## 3. Résultats du test d'ouverture et performances UE5 (À COMPLÉTER)

> **Statut actuel :** **NON EXÉCUTÉ** sur ce poste faute d'installation d'Unreal Engine 5.  
> Ne pas déclarer de FPS tant que la mesure réelle n'a pas été relevée dans l'éditeur.

- **Version exacte d'UE5 utilisée :** *(ex. UE 5.3.2 / 5.4.4)*
- **Nom du projet `.uproject` :** *(à renseigner)*
- **Réglages appliqués :** Lumen OFF / Ray Tracing OFF / Virtual Shadow Maps OFF / Nanite OFF / Scalability Low-Medium
- **Ouverture du projet sans erreur critique :** `[ ] Oui  [ ] Non`
- **Temps de chargement initial (compilation shaders incluse) :** *(à mesurer)*
- **FPS mesuré en Play-In-Editor (`stat fps` / `stat unit`) :** *(à mesurer — ne pas estimer)*
- **Stabilité observée (crash, freeze, VRAM saturée) :** *(à noter)*
- **Adaptations effectuées si instable :** *(à documenter avant d'ajouter du contenu)*
