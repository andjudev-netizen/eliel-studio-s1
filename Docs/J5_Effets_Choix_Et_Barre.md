# J5 — Brancher les effets des choix (+1 vert / −1 rouge) sur `BP_GameState_S1` et `WBP_RelationBar`

**Date :** 23/12/2026 (suite directe de `49eda30`)  
**Responsables :** **David** (Blueprint `BP_NPC_Base`, `BP_GameState_S1`, `WBP_RelationBar`), **Eliel** (validation des répliques et des effets), **Mani** (préparation intégration blockout `Art_3D/Cocody/J3/` pour J6)  
**Prérequis J4 :** `WBP_RelationBar` rempli (Designer + `UpdateBar()`), `BranchE (else) → BranchR` vérifié et touches `E`/`R` câblées dans `BP_NPC_Base`.

---

## 1. Point de vigilance narratif avant de brancher `−1` rouge

Dans `scripts/ue5_j4_build.py`, les répliques actuelles sont :
- **`[E]`** : *« Oui, je suis admis ! »* → *« Ami: Super ! On fete ca ce soir ! »* (bienveillant → **`+1` vert**)
- **`[R]`** : *« Pas encore vu... »* → *« Ami: Ca va venir, courage. On attend les resultats ensemble. »* (**encouragement, pas blessant !**)

**Recommandation J5 (à valider avec Eliel) :**
- Option A *(conforme à la spec couleur rouge/jaune/vert)* : remplacer `[R]` par un choix froid/blessant (ex. *« [R] Laisse-moi tranquille, j'ai pas envie d'en parler. »* → *« Ami: OK... sympa l'ambiance. »*) pour que **`Relation_Ami - 1` (rouge ~33 %)** soit cohérent avec la scène.
- Option B *(conserver le texte actuel)* : garder `[R]` neutre (`0` jaune) et ajouter un 3e choix `[T]` blessant (`−1` rouge) en revue.

---

## 2. Architecture J5 propre (`BP_GameState_S1` → source unique)

> **Déjà créé et sauvegardé dans `BP_GameState_S1.uasset`** (via `scripts/ue5_j5_apply.py`, `compile=True`) : catégories/infobulles, Event Dispatcher **`OnRelationChanged`**, et les 3 squelettes de fonctions **`AddRelationAmi`**, **`AddRelationMere`**, **`TrySpendArgent`**. Il reste à poser les paramètres et les nœuds internes (mathématiques/clamp non exposés en Python UE 5.9).

Ajouter les paramètres et corps internes de ces **3 fonctions** (et appeler **`OnRelationChanged`**) :

| Membre dans `BP_GameState_S1` | Signature / Rôle |
| --- | --- |
| **`OnRelationChanged`** *(Event Dispatcher)* | Appelé à chaque changement de relation (permet à `WBP_RelationBar` de se rafraîchir **uniquement quand la valeur change**, zéro polling Tick !) |
| **`AddRelationAmi(Delta : Integer)`** | `Relation_Ami = Clamp(Relation_Ami + Delta, -3, 3)` → appelle `OnRelationChanged` |
| **`AddRelationMere(Delta : Integer)`** | `Relation_Mere = Clamp(Relation_Mere + Delta, -3, 3)` → appelle `OnRelationChanged` |
| **`TrySpendArgent(Montant : Integer) : Boolean`** | Si `Argent >= Montant` : `Argent -= Montant`, retourne `true` ; sinon retourne `false` (plancher `0` garanti) |

---

## 3. Câblage J5 dans `BP_NPC_Base` (effets des choix)

### Branche `[E]` (choix positif → vert)
```text
BranchE (True)
  → PrintString (réponse positive de l'Ami)
  → Get Game State → Cast To BP_GameState_S1
  → Call AddRelationAmi(+1)           // 0 → +1 (~67 %, vert clair)
  → SET bChoixBACReussi = true
  → SET bPromptShown = false
  → SET bChoixFait = true             // nouvelle booléenne anti-rejeu sur l'overlap
```

### Branche `[R]` (choix blessant → rouge)
```text
BranchR (True)
  → PrintString (réponse froide de l'Ami)
  → Get Game State → Cast To BP_GameState_S1
  → Call AddRelationAmi(-1)           // 0 → -1 (~33 %, rouge clair)
  → SET bPromptShown = false
  → SET bChoixFait = true
```

### Garde-fou d'overlap recommandé (`ReceiveActorBeginOverlap`)
1. Tester `OtherActor == Get Player Character` (sinon un autre acteur ou trigger pourrait déclencher le dialogue).
2. Tester `NOT bChoixFait` (sinon le joueur pourrait farmer `Relation_Ami` jusqu'à `+3` ou `-3` en entrant/sortant de la sphère — sauf si on ajoute un bouton **Debug Reset** ou une séquence de tests J5).

> **Astuce de test J5 pour voir tous les paliers `-3..+3` :** ajouter temporairement dans `BP_NPC_Base` (ou `BP_ThirdPersonPlayerController`) deux raccourcis debug (`+` / `-` ou `PageUp` / `PageDown`) appelant `AddRelationAmi(+1)` / `AddRelationAmi(-1)` — à retirer avant la build de revue J7.

---

## 4. Raccordement `WBP_RelationBar` sur `OnRelationChanged`

Dans `WBP_RelationBar` → `Event Construct` :
1. Appeler immédiatement `UpdateBar()` (affiche jaune `50 %` dès le chargement).
2. `Get Game State` → `Cast To BP_GameState_S1` → **`Bind Event to OnRelationChanged`** → appelle `UpdateBar()`.
3. *(Si `OnRelationChanged` n'est pas encore créé : le Timer `0.2 s` décrit dans `Docs/J4_Variables_Dialogue.md §3bis` reste un excellent substitut sans Tick.)*

---

## 5. Matrice de test J5 (à exécuter en PIE dans `UE5_Project/EPS_Game/`)

| Test | Scénario | Résultat attendu | Statut |
| --- | --- | --- | --- |
| **T1** | Lancement Play, approche du PNJ | `BarreRelation` visible face caméra (`Space=Screen`), **jaune à `50 %`**, `Relation_Ami = 0` | `[ ]` |
| **T2** | Choix `[E]` | Réponse positive, `Relation_Ami = +1`, `bChoixBACReussi = true`, barre **vert clair `~67 %`** | `[ ]` |
| **T3** | Choix `[R]` *(depuis `0`)* | Réponse froide, `Relation_Ami = -1`, barre **rouge clair `~33 %`** | `[ ]` |
| **T4** | Bornes `-3` et `+3` *(via debug ou rejeu)* | `Clamp(-3, 3)` actif : `-3` = `0 %` rouge sombre, `+3` = `100 %` vert vif, jamais `-4` ni `+4` | `[ ]` |
| **T5** | Temps (`TempsHeureJeu`) | Départ `8.0`, avance de **`+1.0`** toutes les **`112,5 s`** réelles (`45 min` = 1 journée) | `[ ]` |
| **T6** | Budget (`Argent`) & perf | Départ `3000 FCFA`, `TrySpendArgent(4000)` retourne `false` sans passer en négatif ; `stat fps` / `stat unit` relevés sur GPU intégré | `[ ]` |

---

## 6. Préparation de la bascule vers J6 (séquence arrivée campus)
- **Mani (`Art_3D/Cocody/J3/`) :** `Cocody-J3.glb` et `reperes.json` (`Arret nord`, `Passage`, `Entree campus`, `Cour`, `Residence`, `Commerce`, `Terrain`) sont prêts à servir de référence de proportions pour le blockout UE5 (`Content/Maps/`).
- **David :** après validation T1–T6, dupliquer le pattern `BP_NPC_Base` pour **`Mere`** (`Relation_Mere`, `bChoixSortie`) et relier la scène 1 (`bChoixBACReussi`) à la zone `Entree campus` / `Cour`.
- **Eliel :** valider les textes définitifs S1, les montants `Argent` (FCFA) et les seuils de relation pour figer le **Mini-GDD (J7)**.
