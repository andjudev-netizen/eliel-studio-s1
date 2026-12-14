# J2 — Architecture technique (David, développeur gameplay)

**Date :** 09/12/2026 (J2) · **Preuve J2 (part David) :** architecture courte — ce document
**Entrées des autres :**
- Eliel : **synopsis d'ouverture « Jour 1 » reçu et déposé** → `Docs/J1_Synopsis_Ouverture_Eliel.md` (résultats du BAC → soirée → lendemain, choix sortir/conduite, décès du père). Reste à préciser par Eliel : découpage minuté des 15 premières minutes, identités, lieux exacts, circonstances du meurtre/enquête.
- Mani : plan schématique du secteur (campus, résidence, commerce, arrêt) → `Art_3D/` **pas encore déposé** *(bloque le placement des PNJ/triggers, pas les systèmes)*

> Périmètre J2 = **identifier les systèmes et leurs schémas simples**. Aucune implémentation détaillée aujourd'hui : J3 = test personnage/caméra + interaction « parler » ; J4 = dialogue à 2 choix ; J5 = choix → variable ; J6 = séquence arrivée campus.

---

## 1. Vue d'ensemble — la boucle de jeu Semaine 1

Le joueur se déplace, approche un PNJ ou un objet, interagit, fait un choix dans un dialogue, voit une variable changer (relation, argent, temps), la quête avance, et l'état est conservé.

```mermaid
flowchart LR
    subgraph JOUEUR["Joueur (personnage Third Person)"]
        DEPL["Se déplacer / caméra"]
    end
    DEPL --> APPR["Approcher un PNJ / objet"]
    APPR --> INTERACT["Système Interaction<br/>(touche E = « parler »)"]
    INTERACT --> DIALOGUE["Système Dialogue<br/>(répliques + choix)"]
    DIALOGUE -->|choix fait| EFFET["Effets sur les variables<br/>(relation, argent, temps, flags)"]
    EFFET --> QUETE["Système Quête<br/>(objectif atteint ?)"]
    QUETE -->|objectif complété| ETAT["Système Sauvegarde<br/>(session J5, fichier plus tard)"]
    ETAT --> DEPL
    DIALOGUE -->|dialogue terminé| DEPL
```

**Source unique des variables d'état :** `BP_GameState_S1` (hérite `GameStateBase`), accessible par tous les systèmes via `Get Game State`. Aucun système ne stocke son propre argent/relation en double : il lit/écrit dans le GameState.

---

## 2. Système Interaction

**Rôle :** détecter ce que le joueur peut activer à proximité et déclencher l'action (parler à un PNJ en premier).

### Schéma

```mermaid
flowchart TD
    A["Joueur entre dans la zone<br/>d'un acteur interactif"] --> B["Prompt affiché :<br/>« E — Parler » (WBP_InteractionPrompt)"]
    B --> C{"Joueur appuie sur E<br/>et aucun dialogue actif ?"}
    C -->|Non| B
    C -->|Oui| D["Appel Interact(Player)<br/>de l'interface BPI_Interactable"]
    D --> E["L'acteur répond :<br/>PNJ → ouvre le dialogue<br/>Objet → effet direct (plus tard)"]
    E --> F["Le joueur quitte la zone :<br/>prompt retiré"]
```

### Contrats

| Élément | Détail |
|---|---|
| Interface | `BPI_Interactable` — fonctions `Interact(PlayerPawn)`, `GetInteractionText() -> Text`, `CanInteract() -> Bool` |
| Détection | Zone de proximité (sphère de collision `Overlap`) sur l'acteur interactif — simple, pas de trace chaque frame |
| Acteurs concernés | `BP_NPC_Base` (J3), futurs objets (commerce, arrêt…) |
| Règles | Une seule interaction à la fois ; interaction impossible pendant un dialogue actif ; le prompt disparaît quand le joueur s'éloigne |

---

## 3. Système Dialogue

**Rôle :** afficher des répliques, proposer des réponses, appliquer les effets du choix (J4 : 2 réponses ; J5 : conséquence sur une variable).

### Schéma

```mermaid
flowchart TD
    A["PNJ.interact"] --> B["Charger la réplique<br/>DT_Dialogues[DialogueID]"]
    B --> C["WBP_Dialogue affiche :<br/>locuteur + texte temporaire"]
    C --> D{"La réplique a-t-elle<br/>des choix ?"}
    D -->|Non| E["Suivante / Fin"]
    D -->|Oui| F["Afficher les réponses<br/>(J4 : 2 choix)"]
    F --> G["Joueur choisit"]
    G --> H["Appliquer les effets du choix<br/>(ex. Relation +1 sur le GameState)"]
    H --> I["Réplique suivante (NextLineID)<br/>ou fin de dialogue"]
    I --> C
    I -->|fin| J["Fermer le widget,<br/>redonner le contrôle au joueur"]
```

### Données (DataTable, textes temporaires — ton ivoirien validé par Eliel en J5)

| Colonne `DT_Dialogues` | Type | Rôle |
|---|---|---|
| `DialogueID` | Nom (row) | Identifiant de la réplique, ex. `PNJ01_Ligne01` |
| `SpeakerName` | Text | Nom affiché du PNJ |
| `LineText` | Text | Réplique (texte fictif en J3/J4) |
| `Choices` | Tableau de `FDialogueChoice` | Réponses proposées (vide = pas de choix) |
| `NextLineID` | Nom | Réplique suivante si pas de choix |

`FDialogueChoice` = `{ ChoixText, NextLineID, Effets[] }` où chaque effet = `{ Variable (Relation/Argent/Temps/Flag), Cible (PNJ ID), Valeur }`.
Exemple J5 cible : choix « Être poli » → `Relation[PNJ01] + 1`, visible immédiatement dans le GameState.

### Règles

- Pendant un dialogue : entrées du personnage coupées (pas de déplacement), curseur souris libéré pour cliquer un choix.
- Aucun service IA payant : dialogues écrits dans la DataTable (J4).
- Le dialogue ne connaît pas l'argent/la relation en direct : il **émet des effets**, le GameState les applique.

---

## 4. Système Quête (première mission)

**Rôle :** suivre l'objectif courant et dire quand il est complété. Mission S1 = la séquence d'arrivée au campus (testée en J6).

### Machine à états (une quête)

```mermaid
stateDiagram-v2
    [*] --> NonCommencée
    NonCommencée --> Active: objectif0 activé<br/>(ex. arriver au campus)
    Active --> Active: progression<br/>(atteindre un trigger, parler à un PNJ)
    Active --> Terminée: tous les objectifs<br/>complétés
    Terminée --> [*]
```

### Modèle

| Élément | Détail |
|---|---|
| `BP_QuestManager` | Acteur/Composant unique (porté par le GameMode) : liste des quêtes, quête active, avancement |
| `FQuestObjective` | `{ ObjectiveID, Description, Type, TargetID, bCompleted }` — Type ∈ {`ReachLocation`, `TalkToNPC`, `MakeChoice`} |
| Événements entrants | `OnObjectiveEvent(Type, TargetID)` appelé par les triggers (zone campus), les PNJ (fin de dialogue), les choix |
| Sortie | `OnQuestCompleted(QuestID)` → journal/objectif suivant + sauvegarde |

J2 ne définit que le modèle ; l'implémentation minimale visée est J6 (trigger d'arrivée au campus). Pas de journal de quêtes UI complet en S1.

---

## 5. Système Sauvegarde

**Rôle :** conserver l'état du jeu. Deux niveaux, dans cet ordre :

| Niveau | Quand | Mécanisme |
|---|---|---|
| **Session** (preuve S1, J5) | J5 | Variables du `BP_GameState_S1` en mémoire — le choix modifie une variable observable dans la session |
| **Fichier** (conception J2, implémentation après S1) | Après validation du parcours | `BP_SaveGame_S1` (`USaveGame`) : `SaveGameToSlot(SlotName="EPS_Slot1", 0)` / `LoadGameFromSlot` |

### Contenu sauvegardé (versionné)

```text
BP_SaveGame_S1  (SaveVersion = 1)
├── TempsHeureJeu        (float)      — heure fictive du jeu
├── Argent               (int)        — en francs (FCFA)
├── Relations            (Map Nom->int) — par PNJ (PNJ01, PNJ02, PNJ03)
├── FlagsChoix           (Map Nom->bool / tableau) — choix faits
├── QueteActiveID + ObjectifsComplétés
└── (plus tard) Position du joueur
```

### Règles

- Version explicite (`SaveVersion`) dès le premier fichier, pour migrer ensuite.
- Jamais de sauvegarde en plein dialogue.
- Le chargement reconstruit le `GameState` puis la quête — les systèmes ne lisent jamais le fichier directement.

---

## 6. Variables d'état centrales (préparation J4, Eliel + David)

| Variable | Type | Valeur initiale | Qui l'écrit | Qui la lit |
|---|---|---|---|---|
| `TempsHeureJeu` | float | 8.0 (8h) | Dialogues (effets), quêtes | Affichage, dialogues conditionnels |
| `Argent` | int (FCFA) | 500 | Effets de choix, futur commerce | Dialogues, commerce |
| `Relations[PNJxx]` | Map Nom→int | 0 | Effets de choix | Dialogues (réactions des PNJ) |
| `FlagsChoix` | Map Nom→bool | false | Choix du joueur | Quêtes, dialogues de retour |

Fonctions du GameState : `AddArgent(int)`, `AddRelation(PNJ_ID, int)`, `SetFlag(Nom)`, `GetFlag(Nom) -> bool` — bornes à définir en J4 avec Eliel (plafonds, valeurs négatives possibles ?).

---

## 7. Plan des assets à créer (J3 → J6)

Tous sous `UE5_Project/EPS_Game/Content/Gameplay/`, Blueprint uniquement (pas de C++ en S1).

| Asset | Type | Système | Créé en | Dépend de |
|---|---|---|---|---|
| `BPI_Interactable` | Interface Blueprint | Interaction | J3 | — |
| `BP_NPC_Base` | Actor (implémente l'interface) | Interaction + Dialogue | J3 | Interface |

> **Avance J2 (squelette testé) :** `scripts/ue5_j2_skeleton.py` (Python éditeur) a créé et sauvegardé `BP_NPC_Base` (Actor vide) + dossiers `Gameplay/Systems|UI|Data`, vérifiés par rechargement dans l'éditeur (14/12/2026, EXIT=0, 0 erreur au chargement du projet). Limite constatée : l'API Python UE 5.9 n'expose pas le type « interface » sur `BlueprintFactory` — `BPI_Interactable` sera donc créé manuellement en J3 (30 s dans l'éditeur), pas par script.
| `WBP_InteractionPrompt` | Widget | Interaction | J3 | — |
| `DT_Dialogues` | DataTable | Dialogue | J4 | `FDialogueChoice` (struct) |
| `WBP_Dialogue` | Widget | Dialogue | J4 | DataTable |
| `BP_GameState_S1` | GameStateBase | Variables | J4 | — (J5 : relié au choix) |
| `BP_QuestManager` + `FQuestObjective` | Actor + Struct | Quête | J6 | GameState, triggers Mani |
| `BP_SaveGame_S1` | SaveGame | Sauvegarde | Après S1 | GameState |

### Ordre d'implémentation (chaque étape = preuve du planning)

1. **J3** — Personnage/caméra du template testés ; `BPI_Interactable` + `BP_NPC_Base` : touche « parler » affiche un texte fictif.
2. **J4** — `DT_Dialogues` + `WBP_Dialogue` : dialogue à 2 choix, sans IA payante ; variables définies avec Eliel.
3. **J5** — Un choix du dialogue écrit dans `BP_GameState_S1` (ex. relation +1), observable en session.
4. **J6** — Séquence d'arrivée au campus jouable + `BP_QuestManager` minimal (trigger) ; liste des bugs.
5. **J7** — Build présentée, stabilité/perf consignées.

---

## 7bis. Mapping du synopsis « Jour 1 » (Eliel) → systèmes

| Scène du synopsis | Systèmes mobilisés | Choix joueur | Variables / flags proposés (à valider Eliel) |
|---|---|---|---|
| 1a. Listes d'admis du BAC, retrouver son nom | Interaction (panneau/liste = interactable), Quête (`ReachLocation` + interact) | Retrouver son nom soi-même | `BAC_Reussi = true` |
| 1b. Appel à la mère (cinématique courte) | Dialogue (PNJ Mère, hors présence) | — (information) | `Relation[Mere] +1` (proposition) |
| 1c. Trajet moto jusqu'à la maison | **Conduite — hors périmètre S1** (véhicules exclus du planning S1) : en prototype S1, remplacé par un trajet à pied / trigger d'arrivée | — | Objectif de quête `RentrerMaison` via trigger |
| 1d. Fête familiale à la maison | Dialogue (Mère, proches) | Répondre à la famille | `Relation[Mere]`, `Relation[Proches]` |
| 2. Soir : invitation des amis + inquiétude de la mère (le père n'est pas rentré) | Dialogue (Ami, Mère) | **Sortir ou non** | `SortieChoisie` (bool), `Relation[Mere] ±` selon le choix |
| 3. Soirée : conduite pendant la sortie | Dialogue (choix), Quête | **Rester sobre / modération / boire excessivement** ; prendre ou non le guidon | `ConduiteSoiree` (Sobre/Modere/Excessif), `GuidonIvresse` (bool) |
| 3b. Contrôle de police si guidon en état d'ivresse | Événement de quête (conséquence) | — (conséquence du choix) | `ControlePolice = true`, `Relation[Mere] −`, `Argent −` (frais/aide, à quantifier) ; branches selon les moyens des familles (texte) |
| 4. Lendemain : le choc, le père assassiné (entre minuit et 2 h) | Quête principale (fil narratif), dialogues (inconnus présents) | Poursuivre ses études / soutenir sa famille / enquêter (liberté, pas de linéarité) | `PereDecede = true`, `EnqueteOuverte = true` ; fil conducteur post-ouverture |

**Chaîne de quête principale proposée (squelette J6) :**
`Q_Jour1`: 1 Trouver son nom sur les listes → 2 Appeler/partir de la mère → 3 Rentrer à la maison (trigger) → 4 Fête familiale (parler) → 5 Invitation + inquiétude (choix sortir) → 6 Soirée (choix de conduite) → 7 Retour de nuit (sobre : sans incident / ivresse au guidon : contrôle) → 8 Lendemain : découverte (cinématique/dialogue) → objectif ouvert : comprendre les circonstances.

**Écart à trancher avec Eliel (important) :** le planning S1 vise une démo « secteur universitaire + arrivée au campus (J6) », alors que le synopsis Jour 1 se déroule lieu des résultats → maison → sortie → maison. Proposition David : le prototype S1 **teste les mêmes systèmes** avec une séquence jouable courte adaptée au mini-secteur de Mani (panneau des listes, ami, mère en dialogue téléphonique, arrivée à un trigger), sans moto, police ni nuit complète — ceux-ci restent des systèmes post-S1 déjà prévus dans l'architecture. Décision Eliel requise en revue J3/J7.

## 8. Décisions ouvertes (à valider avec Eliel / Mani)

| # | Question | Impact | Bloque J2 ? |
|---|---|---|---|
| 1 | Synopsis Jour 1 **reçu** ; reste : découpage minuté 15 min, fiches des 3 PNJ (Eliel, J3), quantification des effets du tableau §7bis | Contenu réel des dialogues/choix | Non — architecture prête, effets proposés à valider |
| 6 | Écart synopsis Jour 1 (maison/rue) vs objectif S1 (secteur universitaire, arrivée campus J6) — tranche d'Eliel en §7bis | Quelle séquence jouable le prototype S1 démontre | Non — systèmes identiques dans les deux cas |
| 2 | Plan du secteur + emplacements (Mani) | Placement PNJ, triggers de quête | Non — les systèmes sont indépendants des lieux |
| 3 | Touche d'interaction par défaut : `E` clavier (+ clic souris en secours ?) | Input mapping | Non — `E` proposé, à confirmer J3 |
| 4 | Sauvegarde fichier en S1 ou seulement mémoire session ? | Preuve obligatoire J5 = session ; fichier = post-S1 proposé | Non |
| 5 | Bornes des variables (argent négatif ? relation max ?) | Règles J4 avec Eliel | Non |

---

## 9. Critère de validation J2 (part David)

- [x] Les 4 systèmes nécessaires sont identifiés : interaction, dialogue, quête, sauvegarde — chacun avec rôle, contrat et schéma simple.
- [x] Un plan d'assets Blueprint et un ordre d'implémentation J3→J6 alignés sur les preuves du planning.
- [ ] Relecture par Eliel et Mani : les trois membres doivent pouvoir expliquer ce que fait chaque système (validation collective, réunion J7 au plus tard).
