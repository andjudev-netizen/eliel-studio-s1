# Eliel Poster Studio — Prototype Semaine 1

Dépôt de travail pour le prototype PC (simulation de vie ivoirienne en monde ouvert après le BAC).

## Structure du dépôt et responsables

| Dossier | Responsable | Contenu |
| --- | --- | --- |
| `Docs/` | **Eliel** (Chef de projet) | Pitch 1 page, mini-GDD (3 à 5 pages), déroulé 15 min, fiches PNJ, comptes rendus de revue |
| `Docs/J1_VERIFICATION_TECHNIQUE.md` | **David** (Développeur gameplay) | Fiche de vérification d'ouverture UE5 et de mesure des performances J1 |
| `Art_3D/` | **Mani** (Artiste 3D / Unreal) | Références visuelles (campus, rue, résidence), plan 2D schématique, fichiers sources Blender / blockout |
| `UE5_Project/` | **David** (systèmes/BP/C++) & **Mani** (maps/blockout) | Projet Unreal Engine 5 Third Person léger (voir répartition interne ci-dessous) |
| `Templates/UE5_Config_Leger/` | **David** (Développeur gameplay) | Préréglages UE5 modestes (Lumen et Ray Tracing désactivés pour GPU intégrés) |

### Répartition interne dans `UE5_Project/<NomProjet>/`
- `Config/` — **David** : paramètres moteur, entrées, qualité graphique modeste.
- `Source/` — **David** : code gameplay (si C++ activé).
- `Content/Gameplay/` — **David** : personnage Third Person, caméra, interactions, PNJ, variables d'état.
- `Content/Maps/` — **Mani** : niveaux blockout, volumes bâtiments, trottoirs, éclairage optimisé.
- `Content/Audio/` — **Eliel** : références sonores et sons temporaires.

## Règles de gestion (Semaine 1)
1. **Dépôt privé partagé** : ne jamais commettre `Binaries/`, `DerivedDataCache/`, `Intermediate/`, `Saved/` ni `.vs/`.
2. **Git LFS recommandé** pour les fichiers binaires (`.uasset`, `.umap`, images, audio, `.blend`, `.fbx`).
3. **Règle de démarrage** : uniquement du blockout simple et des textes temporaires avant validation du parcours initial.
4. **GPU intégrés** : démarrer UE5 avec les paramètres modestes, **Lumen désactivé** et **Ray Tracing désactivé**.

## Création du projet UE5 — FAIT en J1 (08/12/2026, David)

Le projet existe : **`UE5_Project/EPS_Game/`** (UE 5.9, Third Person Blueprint léger). Ouverture vérifiée sans erreur — mesures dans `Docs/J1_VERIFICATION_TECHNIQUE.md`, mode d'emploi dans `UE5_Project/README.md`. Git LFS requis avant le premier `git pull` (assets template ≈ 129 Mo).

Pour recréer le projet from scratch (sur un poste avec UE5 installé) :
1. Ouvrir **Unreal Engine 5** -> **Games** -> **Third Person** (Blueprint, *Starter Content* décoché pour rester léger, *Maximum* ou *Scalable* selon besoin).
2. Choisir le dossier cible : `UE5_Project/` (ex. projet nommé `ProjetS1`).
3. Copier les réglages de `Templates/UE5_Config_Leger/` dans `UE5_Project/<NomProjet>/Config/`.
4. Ouvrir le projet, vérifier l'ouverture sans erreur et noter les mesures dans `Docs/J1_VERIFICATION_TECHNIQUE.md`.
5. Pousser sur le dépôt Git privé distant (`git remote add origin <URL_PRIVEE>` puis `git push -u origin main`).
