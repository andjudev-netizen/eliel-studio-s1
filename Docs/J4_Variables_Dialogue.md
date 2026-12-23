# J4 — Variables (temps/argent/relation/choix), dialogue à 2 choix et barre de relation (David)

**Date :** 16/12/2026 (J4) · **Mis à jour :** 23/12/2026 (intégration `Argent/Relations/Choix`, `WBP_RelationBar` et audit J4→J5)  
**Preuves J4 (part David) :** `BP_GameState_S1`, `BP_GameMode_S1` (défaut projet), `BP_NPC_Base` (dialogue 2 choix + composant `BarreRelation` à `z=210`), `WBP_RelationBar` créé et compilé (`49eda30`).  
**Entrées des autres :** synopsis J1 d'Eliel déposé (`Docs/J1_Synopsis_Ouverture_Eliel.md`), maquette Cocody J2/J3 (`Art_3D/Cocody/J3/`) et modèles héros (`Art_3D/Heros/`) déposés. Les règles d'effet chiffrées ci-dessous restent **à valider par Eliel** en revue.

---

## 1. Variables d'état — état actuel dans `BP_GameState_S1` (`49eda30`)

> **Historique :** retiré le 16/12/2026 (validation Eliel en attente), recréé le 22/12/2026 avec `TempsHeureJeu` validée (**1 jour = 45 min réelles**), puis complété le 23/12/2026 avec `Argent=3000`, `Relation_Ami=0`, `Relation_Mere=0`, `bChoixBACReussi=false`, `bChoixSortie=false` (règles d'effet encore à confirmer par Eliel).

| Variable | Type | Défaut | Règles actuelles / proposées | Écrit par | Lu par |
| --- | --- | --- | --- | --- | --- |
| `TempsHeureJeu` | `Float` | `8.0` | **Validée le 22/12/2026 : 1 jour de jeu = 45 min réelles** (`24 / 2700 = 0.008888888888888889` h/s ; 1 h de jeu = 112,5 s réelles) ; `Temps = Fmod(Temps + DeltaSeconds × 24/2700, 24)` | Tick du GameState | Dialogues conditionnels, HUD futur |
| `Argent` | `Integer` (FCFA) | `3000` | Intégrée le 23/12 ; proposition : plancher `0` (jamais négatif en S1), montants à valider par Eliel | Choix, futur commerce | Dialogues, commerce |
| `Relation_Ami` | `Integer` | `0` | Intégrée le 23/12 ; échelle `-3 .. +3` en S1 (`+1` bienveillant, `-1` blessant), clampée | Choix de dialogue (J5) | `WBP_RelationBar`, répliques |
| `Relation_Mere` | `Integer` | `0` | Intégrée le 23/12 ; même échelle `-3 .. +3` (scènes 1–3 du synopsis) | Choix de dialogue | Dialogues |
| `bChoixBACReussi` | `Boolean` | `false` | Intégrée le 23/12 ; posée quand le joueur confirme sa réussite au BAC | Choix `[E]` / liste des admis | Quête d'ouverture |
| `bChoixSortie` | `Boolean` | `false` | Intégrée le 23/12 ; choix sortir/rester du soir (scène 2) | Choix de dialogue | Quête, scène 3 |

**Écart assumé vs architecture J2 §6 :** les relations sont des variables individuelles (`Relation_Ami`, `Relation_Mere`) plutôt qu'une `Map<Name, int>` — l'API Python 5.9 ne crée pas de `Map` par nom, et 2 PNJ suffisent en S1.

**Accès :** source unique `BP_GameState_S1` via `Get Game State → Cast To BP_GameState_S1`. Aucun PNJ ni widget ne stocke de copie d'état.

### 1bis. Graphe d'avancement du temps (drag GUI, ~3 minutes)
Dans `BP_GameState_S1` → EventGraph :
1. **Event Tick** → exec vers **SET `TempsHeureJeu`**
2. **× (float)** : `A` ← `DeltaSeconds` ; `B` ← `0.008888888888888889` (`24 / 2700`)
3. **+ (float)** : `A` ← GET `TempsHeureJeu` ; `B` ← sortie du `×`
4. **Fmod** : `X` ← sortie du `+` ; `Y` ← `24`
5. Sortie `Fmod` → entrée de `SET TempsHeureJeu`. Compile → Play (`+1 h` toutes les `112,5 s` réelles).

---

## 2. Dialogue à 2 choix du PNJ (`BP_NPC_Base`) — audit & correctif

Chaîne visée :

```text
ReceiveActorBeginOverlap
  → PrintString « Alors, tu as trouvé ton nom sur la liste ? »
  → PrintString « [E] Oui, je suis admis !    [R] Pas encore vu... »
  → SET bPromptShown = true

ReceiveTick
  → BranchE (bPromptShown ET E) → réponse E → SET bPromptShown = false
     └─ Else → BranchR (bPromptShown ET R) → réponse R → SET bPromptShown = false
```

> **Correctif détecté lors de l'audit J4 (`scripts/ue5_j4_build.py`) :** dans la version initiale, `ReceiveTick.then` était connecté deux fois (`BranchE` puis `BranchR`). En Blueprint, une pin d'exécution `then` n'accepte qu'**une seule** connexion sortante : **la branche `[R]` écrasait `[E]`**. Le script `scripts/ue5_j4_build.py` a été corrigé pour chaîner **`BranchE (else) → BranchR (execute)`**. **Vérifier aussi visuellement dans `BP_NPC_Base`** que `BranchE.else` est bien relié à `BranchR.execute` !

> **Alternative propre (Enhanced Input) :** `IA_Interact` (`E`) et `IA_Choix2` (`R`) existent déjà dans `/Game/Input/Actions/` et sont mappés dans `IMC_Default`. Ils éviteront le polling sur `Event Tick` si vous basculez dessus en J5.

### Fin du câblage des touches (2 minutes dans l'éditeur)
1. Ouvrir `BP_NPC_Base` → EventGraph.
2. Ajouter **2× `Is Input Key Down`** (`Key = E` et `Key = R`).
3. Sur chacun : tirer `Target` → **`Get Player Controller`**.
4. Relier `Return Value` → entrée **`A`** du `AND` correspondant.
5. Vérifier le chaînage **`ReceiveTick → BranchE`** et **`BranchE (False/Else) → BranchR`**.
6. Compile → Play → approcher le PNJ → tester **`E`** puis **`R`**.

---

## 3. Preuve J4 (part David)

- [x] `TempsHeureJeu` validée le 22/12/2026 (`1 jour = 45 min réelles`) et intégrée (`BP_GameState_S1`, défaut `8.0`, tick activé, via `BP_GameMode_S1`)
- [ ] Graphe d'avancement du temps §1bis câblé en GUI et testé en Play
- [x] Autres variables ajoutées le 23/12/2026 (`Argent=3000`, `Relation_Ami=0`, `Relation_Mere=0`, `bChoixBACReussi=false`, `bChoixSortie=false`)
- [x] Interaction PNJ (overlap → texte + 2 choix affichés) et branches E/R créées
- [ ] Chaînage `BranchE (else) → BranchR` vérifié + touches `E`/`R` branchées en GUI (§2)
- [x] `WBP_RelationBar` créé et compilé + composant `BarreRelation` sur `BP_NPC_Base` à `z=210` (`49eda30`)
- [x] `BarreRelation` corrigé en **`WidgetSpace.SCREEN`**, `DrawSize = (220, 56)`, `DrawAtDesiredSize = True` (`scripts/ue5_j5_apply.py`)
- [x] Chaînage **`BranchE.else → BranchR.execute`** corrigé et sauvegardé dans `BP_NPC_Base` (`scripts/ue5_j5_apply.py`, `compile=True`)
- [x] `BP_GameState_S1` préparé pour J5 : catégories/infobulles, Event Dispatcher `OnRelationChanged` et squelettes de fonctions `AddRelationAmi`, `AddRelationMere`, `TrySpendArgent` (`compile=True`)
- [x] `bChoixFait` ajouté dans `BP_NPC_Base` (garde-fou anti-rejeu J5)
- [ ] Contenu visuel + logique couleur de `WBP_RelationBar` posés dans le Designer/Graph (§3bis)
- [ ] Corps des fonctions J5 + touches `E`/`R` (`IsInputKeyDown`) + graphe temps (§1bis) finalisés dans l'éditeur UE 5.9
- [ ] Validation finale d'Eliel sur les règles chiffrées et la réplique blessante `[R]`

---

## 3bis. Barre de relation — `WBP_RelationBar` (version optimisée J4 → J5)

**Comportement voulu (demande David, 23/12/2026) :** une barre affiche `Relation_Ami` au-dessus de la tête du PNJ (`z=210`) ; **choix blessant = rouge**, **0 = jaune (50 %)**, **bons choix = vert progressif jusqu'à +3 (100 %)**.

| `Relation_Ami` | Formule `(r + 3) / 6` | Remplissage | Couleur LinearColor `(R, G, B, A)` | Aperçu hex |
| --- | --- | --- | --- | --- |
| `-3` | `0.000` | `0 %` *(min visuel possible : `0.05` pour rester visible)* | `(0.55, 0.05, 0.05, 1.0)` | `#8C0D0D` rouge sombre |
| `-2` | `0.167` | `~17 %` | `(0.80, 0.12, 0.10, 1.0)` | `#CC1F1A` rouge |
| `-1` | `0.333` | `~33 %` | `(0.92, 0.30, 0.22, 1.0)` | `#EB4D38` rouge clair |
| `0` | `0.500` | **`50 %`** | `(1.00, 0.80, 0.00, 1.0)` | `#FFCC00` jaune |
| `+1` | `0.667` | `~67 %` | `(0.45, 0.82, 0.30, 1.0)` | `#73D14D` vert clair |
| `+2` | `0.833` | `~83 %` | `(0.15, 0.72, 0.25, 1.0)` | `#26B840` vert |
| `+3` | `1.000` | **`100 %`** | `(0.05, 0.58, 0.18, 1.0)` | `#0D942E` vert vif |

### Réglage recommandé du composant `BarreRelation` (dans `BP_NPC_Base`)
- **Relative Location :** `(0, 0, 210)` *(déjà posé par `scripts/ue5_j4_bar.py`)*
- **Space :** passer de `World` à **`Screen`** *(sinon la barre est inversée / cachée si le joueur contourne le PNJ !)*
- **Draw at Desired Size :** coché (ou `Draw Size = (200, 48)`)

### Remplissage du widget `WBP_RelationBar` (Designer + Graph simplifié, ~5 min)
> **Pourquoi aucun script Python ne remplit l'arbre UMG en UE 5.9 ?** Vérifié en 6 voies dans `49eda30` : `WidgetTree` protégé en lecture/écriture, `construct_widget` non exposé, `new_object` non persisté sans racine, `RootWidget` protégé, export/import texte absent et bibliothèque d'éditeur UMG absente. Ces 2 drags restent donc indispensables dans l'éditeur.

1. **Onglet Designer :**
   - Ajouter une **Vertical Box** (ou `Canvas Panel`) comme racine.
   - Glisser un **Text Block** (`Relation - Ami`, centré, blanc avec légère ombre pour lisibilité).
   - Glisser une **Progress Bar** renommée **`BarAmi`** (`Percent = 0.5`, `Fill Color and Opacity = (1, 0.8, 0, 1)`).
2. **Onglet Graph (formule linéaire — plus simple et sans oubli que 7 `Branch` !) :**
   - Fonction `UpdateBar()` appelée sur **`Event Construct`** + **Timer `0.2 s` (Looping)** *(plus léger sur GPU intégré qu'un `Cast` sur chaque frame `Event Tick` ; voir migration vers Event Dispatcher en J5)*.
   - `Get Game State` → `Cast To BP_GameState_S1` → `Get Relation_Ami`
   - **Pourcentage :** `Percent = Clamp( (ToFloat(Relation_Ami) + 3.0) / 6.0 , 0.0 , 1.0 )` → `BarAmi → Set Percent`.
   - **Couleur (2 branches seulement) :**
     - Si `Relation_Ami < 0` → `Set Fill Color and Opacity` rouge (`Lerp` de rouge clair à rouge sombre selon `Abs(r)/3`, ou rouge `(0.85, 0.14, 0.12, 1.0)`).
     - Sinon si `Relation_Ami == 0` → jaune `(1.0, 0.8, 0.0, 1.0)`.
     - Sinon (`> 0`) → vert (`Lerp` de vert clair à vert vif selon `r/3`, ou vert `(0.15, 0.72, 0.25, 1.0)`).
3. **Compile → Play :** la barre jaune (`50 %`) flotte toujours face caméra au-dessus du PNJ.

*(Aperçu interactif hors ligne de `WBP_RelationBar` et de la boucle complète J4/J5 : ouvrir [`J4_J5_Simulateur_RelationBar.html`](J4_J5_Simulateur_RelationBar.html).)*

---

## 4. Hygiène config & points d'attention (audit du 23/12/2026)
- `UE5_Project/EPS_Game/Config/DefaultGame.ini` : renommé `Third Person BP Game Template` → **`EPS_Game`**.
- `.gitignore` : ajout de `Content/Developers/` et `Content/Collections/`.
- `UE5_Project/EPS_Game/Config/DefaultEngine.ini` : la section `[/Script/AndroidFileServerEditor.AndroidFileServerRuntimeSettings]` est activée (`bEnablePlugin=True`, `bAllowNetworkConnection=True`) — à désactiver si inutile sur le prototype PC S1.
- Deux dossiers UE5 coexistent localement : le **vrai projet Git** est `UE5_Project/EPS_Game/` ; `UE5_Project/CampusPrototype/` est un dossier local non suivi à ne pas confondre lors de l'ouverture de UE 5.9.

## 5. Hors périmètre J4
Widget de dialogue UMG complet, sauvegarde fichier, Cast joueur sur l'overlap, intégration des volumes Blender Cocody J3 : **J5→J6 / post-S1**.
