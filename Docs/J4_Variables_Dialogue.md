# J4 — Variables (temps/argent/relation/choix) et dialogue à 2 choix (David)

**Date :** 16/12/2026 (J4) · **Preuves J4 (part David) :** première interaction PNJ locale démontrable (overlap → texte + choix affichés ; réponses E/R câblées, touches à brancher en GUI — voir §3). **Variables (§1) : `TempsHeureJeu` validée et intégrée le 22/12/2026 (1 jour = 45 min réelles) ; les autres variables restent en proposition en attente de validation d'Eliel (retirées le 16/12).**
**Entrées des autres :** règles détaillées d'Eliel (J4) et volumes/blockout de Mani (J4) **pas encore déposés** — les règles ci-dessous sont les propositions David **à valider par Eliel** en revue.

---

## 1. Variables d'état — TempsHeureJeu intégrée (validée), autres en attente

> ⚠️ **Retiré le 16/12/2026, réintégré partiellement le 22/12/2026 :** un premier `BP_GameState_S1` complet avait été créé puis **supprimé du projet et du dépôt** (validation Eliel en attente). Le **22/12/2026, la règle TempsHeureJeu est validée : 1 journée de jeu = 45 minutes réelles** → `BP_GameState_S1` recréé **limité à `TempsHeureJeu`** (défaut 8.0, tick activé) + `BP_GameMode_S1` (GameState réglé, défaut du projet). **Les autres variables (argent/relations/choix) ont été redonnées le 23/12/2026 sur demande expresse** (`Argent=3000` au départ du personnage, relations à 0, choix à false) — leurs règles d'effet restent à valider par Eliel en revue.

| Variable | Type | Défaut | Règles proposées (à valider Eliel) | Écrit par | Lu par |
|---|---|---|---|---|---|
| `TempsHeureJeu` | Float | 8.0 | **Validée le 22/12/2026 : 1 jour de jeu = 45 min réelles** (24 h / 2700 s ; 1 h de jeu = 112,5 s réelles) ; avance par Tick : `Temps = fmod(Temps + DeltaSeconds × 24/2700, 24)` ; démarre à 8 h | Tick du GameState | Dialogues conditionnels, affichage futur |
| `Argent` *(en attente)* | Integer (FCFA) | **3000 au départ du personnage** (23/12/2026) | Proposition non validée : jamais négatif en S1 (plancher 0) ; montants à quantifier par Eliel | Choix, futur commerce | Dialogues, commerce |
| `Relation_Ami` | Integer | 0 | -3..+3 en S1 ; +1 par choix bienveillant, -1 par choix blessant ; impacte les répliques de retour | Choix de dialogue (J5) | Dialogues (réactions des PNJ) |
| `Relation_Mere` | Integer | 0 | Idem, pour la mère (scènes 1-3 du synopsis) | Choix de dialogue | Dialogues |
| `bChoixBACReussi` | Boolean | false | Posé quand le joueur « trouve son nom » (synopsis scène 1) | Interaction liste des admis | Quête d'ouverture |
| `bChoixSortie` | Boolean | false | Choix sortir/rester du soir (scène 2) | Choix de dialogue | Quête, scène 3 |

**Écart assumé vs architecture J2 §6 :** les relations sont des variables individuelles par PNJ (`Relation_Ami`, `Relation_Mere`) plutôt qu'une MapNom→int — l'API Python 5.9 ne sait pas créer de type Map par nom, et 2 PNJ suffisent en S1. Migration vers une Map = post-S1 si Eliel valide.

**Accès :** tout Blueprint lit/écrit le GameState via `Get Game State` + Cast `BP_GameState_S1` (ou ses fonctions futures). Aucun système ne stocke d'état en double (règle J2).

### 1bis. Graphe d'avancement du temps (drag GUI, ~3 minutes)
Les opérateurs `+`/`×` ne se créent pas via l'API Python 5.9 en mode commande (testé : palette, références helpers, nœuds manuels non persistés). Dans `BP_GameState_S1` → EventGraph :
1. **Event Tick** → exec vers **SET TempsHeureJeu**
2. **× (float)** : A ← `DeltaSeconds` du Tick ; B ← `0.008888888888888889` (24 ⁄ 2700)
3. **+ (float)** : A ← GET `TempsHeureJeu` ; B ← sortie du ×
4. **Fmod** : X ← sortie du + ; Y ← `24`
5. Sortie Fmod → entrée du SET. Compile → Play : la valeur doit avancer en continu (8 h au départ, +1 h toutes les 112,5 s réelles).

## 2. Dialogue à 2 choix du PNJ — état câblé (BP_NPC_Base)

Chaîne complète créée et compilée par script (`scripts/ue5_j4_build.py`, compilations vérifiées True, 0 erreur finale) :

```text
ReceiveActorBeginOverlap
  → PrintString « Alors, tu as trouvé ton nom sur la liste ? »   (variable DialogueTexteFictif)
  → PrintString « [E] Oui, je suis admis !    [R] Pas encore vu... »
  → SET bPromptShown = true
ReceiveTick → BranchE : si (bPromptShown ET touche E) → « Ami: Super ! On fete ca ce soir ! » → SET bPromptShown=false
ReceiveTick → BranchR : si (bPromptShown ET touche R) → « Ami: Ca va venir, courage... »      → SET bPromptShown=false
```

Bloquant équivalent GUI : les nœuds `IsInputKeyDown` (E/R) créés par script ont été **retirés** car leur pin cachée `Target` (PlayerController) refuse toute connexion via l'API Python 5.9 — limite prouvée par 6 tentatives journalisées (palette branches, sens direct/inverse, pins live). Les AND attendent donc leur entrée A.

### Fin du câblage des touches (2 minutes dans l'éditeur)
1. Ouvrir `BP_NPC_Base` → EventGraph. Tu y verras : le texte et les choix affichés à l'overlap, les 2 branches (E/R) avec un AND dont l'entrée **A** est libre.
2. Palier **Is Input Key Down** (recherche palette) ×2 : Key = `E` pour la première, `R` pour la deuxième.
3. Sur chaque nœud : glisser depuis le pin **Target** → choisir **Get Player Controller** dans le menu contextuel (ça crée le nœud et le branche).
4. Brancher **Return Value** de chaque IsInputKeyDown → entrée **A** du AND correspondant (celui qui alimente la branche de la même réponse).
5. Compile → **Play** → approche du PNJ (texte + choix affichés) → **E** = réponse « Super !… », **R** = réponse « Ca va venir… ».

Alternative Enhanced Input déjà préparée en coulisses : assets `IA_Interact` (E) et `IA_Choix2` (R) créés dans `/Game/Input/Actions` et mappés dans `IMC_Default` — si Eliel préfère Enhanced Input aux InputKey, il suffira de poser les nœuds IA correspondants en GUI à la place des IsInputKeyDown.

## 3. Preuve J4 (part David)

- [x] `TempsHeureJeu` **validée le 22/12/2026 (1 jour = 45 min réelles)** et intégrée : `BP_GameState_S1` (variable + défaut 8.0 + tick activé) via `BP_GameMode_S1` (défaut du projet)
- [ ] Graphe d'avancement du temps : drag GUI §1bis ci-dessous (opérateurs +/× non créables en Cmd), puis essai Play (le temps doit avancer de ~1 h de jeu toutes les 112,5 s)
- [x] Autres variables données le 23/12/2026 (demande David) : `Argent=3000` au départ, `Relation_Ami/Mere=0`, `bChoixBACReussi/bChoixSortie=false` dans `BP_GameState_S1` — règles d'effet toujours à valider par Eliel
- [x] Interaction PNJ : overlap → texte du PNJ + proposition des 2 choix affichés à l'écran (chaîne compilée, connexions vérifiées True)
- [x] Branches de choix E/R câblées avec réponses et réinitialisation (`bPromptShown=false`)
- [ ] Branchement final des touches E/R : drag GUI §2 ci-dessus (limite API Python 5.9 documentée), puis essai Play
- [ ] Règles chiffrées (§1) : validation d'Eliel attendue en revue ; effets relation +1 sur le GameState = J5

## 3bis. Barre de relation (demande David, 23/12/2026)

Comportement voulu : une barre affiche le score de relation ; **un choix blessant la fait virer au rouge**, et **les bons choix la remplissent progressivement vers le vert**.

| Relation | Remplissage | Couleur |
|---|---|---|
| -3 | 0 % | rouge sombre |
| -2 | ~17 % | rouge |
| -1 | ~33 % | rouge clair |
| 0 | 50 % | jaune |
| +1 | ~67 % | vert clair |
| +2 | ~83 % | vert |
| +3 | 100 % | vert vif |

Mis en place par script (`scripts/ue5_j4_bar.py`) : widget `WBP_RelationBar` créé dans `Content/Gameplay/UI/` + composant **WidgetComponent `BarreRelation`** sur `BP_NPC_Base` à z=210 au-dessus de la tête, classe du widget réglée. L'arbre UMG est protégé en Python 5.9 (lecture/écriture refusées — testé) : le contenu se pose en drag GUI.

### Remplissage du widget (drag GUI, ~5 minutes)
1. Ouvrir `WBP_RelationBar` → onglet **Designer** : glisser une **Progress Bar** (renommer `BarAmi`, positionner en haut) et un **Text Block** au-dessus (« Relation - Ami »).
2. Onglet **Graph** : **Event Tick** → **Get Game State** → **Cast BP_GameState_S1** → **Get Relation_Ami** → chaîne de **Branch** par palier (-3..+3) : à chaque palier, **Set Percent** sur `BarAmi` (`Espace` du nœud Set Percent : 0 / 0.17 / 0.33 / 0.5 / 0.67 / 0.83 / 1) + **Set Fill Color and Opacity** (rouge-jaune-vert selon le tableau).
3. Compile → Play : la barre flotte au-dessus du PNJ et se colore dès qu'un choix fait varier `Relation_Ami` (effet des choix branché en J5).

## 4. Hors périmètre J4
Widget de dialogue UMG complet, sauvegarde fichier, Cast du joueur sur l'overlap (tout overlap déclenche en v1), volumes de Mani : J5→J6 / post-S1 selon planning.
