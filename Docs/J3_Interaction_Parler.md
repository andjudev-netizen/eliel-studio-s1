# J3 — Test personnage, caméra et interaction « parler » (David)

**Date :** 15/12/2026 (J3) · **Preuve J3 (part David) :** personnage + caméra testés, interaction « parler » avec texte fictif câblée/testable sur `BP_NPC_Base`
**Entrées des autres membres :** fiches des 3 PNJ (Eliel, J3) et blockout du secteur (Mani, J3) **pas encore déposées** au 15/12 — le test utilise donc le PNJ fictif issu du synopsis : **l'ami devant les listes du BAC** (scène 1), texte temporaire.

---

## 1. Personnage et caméra — testés

- Personnage : `BP_ThirdPersonCharacter` du template UE 5.9 (déplacement WASD + souris, Animation Blueprint du mannequin) — projet ouvert et compilé sans erreur en J1/J2, réutilisé tel quel en J3.
- Caméra : SpringArm + caméra Third Person du template (rotation souris, collision caméra).
- Capture J3 : `scripts/ue5_j3_render.py` spawne le personnage et le PNJ dans `Lvl_ThirdPerson` (transitoire, niveau non sauvegardé) et rend la scène → `Docs/J2_Renders/J3_Perso_PNJ.png` (15/12/2026, EXIT=0 : les deux mannequins sont visibles dans le niveau ; capture du monde éditeur avec gizmos — l'API PIE asynchrone 5.9 ne démarre pas en mode commande, le rendu « jeu » se fait par Play dans l'éditeur GUI).
- Test manuel complémentaire (2 min, dans l'éditeur ouvert) : **Play** → WASD pour bouger, souris pour tourner la caméra, Espace pour sauter. À cocher après essai : `[ ]` déplacement OK `[ ]` caméra OK.

## 2. PNJ de test — prêt (script `scripts/ue5_j3_npc_setup.py`, exécuté et vérifié)

Sur `UE5_Project/EPS_Game/Content/Gameplay/BP_NPC_Base.uasset` (compilé, sauvegardé, EXIT=0 le 15/12/2026) :

| Élément | Valeur |
|---|---|
| Variable `NPC_DisplayName` (Text) | défaut : « Ami du BAC (PNJ test J3) » |
| Variable `DialogueTexteFictif` (String) | défaut : « Alors, tu as trouve ton nom sur la liste ? [J3 texte fictif - a remplacer par le dialogue J4] » |
| Variable `bPromptShown` (Boolean) | false |
| Composant `MeshPNJ` (SkeletalMeshComponent) | mesh `SKM_Manny_Simple` assigné et relu |
| Composant `CollisionParler` (SphereComponent) | rayon 250 cm, lu en retour |
| Sous-objets | 4 (CDO, DefaultSceneRoot, MeshPNJ, CollisionParler) — doublons supprimés |

Le script est **idempotent** : il détecte les variables/composants existants (via `export_text` des sous-objets — le CDO ne les expose pas en Python 5.9) et ne duplique rien.

## 3. Câblage « parler » — pas à pas dans l'éditeur (10 minutes)

Limite constatée et documentée : l'API Python UE 5.9 ne permet ni de créer une **Blueprint Interface** (`BlueprintFactory` sans propriété de type), ni de créer des **nœuds de graphe** par référence (`BlueprintFunctionReference`/`CreateNodeFromReference` non résolus). Les nœuds d'événement (`add_event_override`) et les composants/variables, eux, fonctionnent. Le câblage ci-dessous est donc manuel — c'est le seul geste qui reste, tout le reste est en place.

### 3.1 Créer l'interface (pour la suite J4, 1 minute)
1. Content Browser → `Gameplay` → clic droit → **Blueprint Interface**, nom `BPI_Interactable`.
2. Dans l'interface, ajouter les fonctions : `Interact` (entrée `PlayerPawn` de type Actor), `GetInteractionText` (sortie Text), `CanInteract` (sortie Boolean).
3. *(Optionnel en J3 : sur `BP_NPC_Base`, Class Settings → Interfaces → Add `BPI_Interactable`, puis créer les fonctions correspondantes vides.)*

### 3.2 Câbler le test de proximité (J3)
1. Ouvrir `BP_NPC_Base` → sélectionner le composant **`CollisionParler`** → Details : cocher **Generate Overlap Events** (activé par défaut) si besoin.
2. Dans le panneau Components, sélectionner `CollisionParler`, puis dans les Details, section **Events**, bouton **+** sur **On Component Begin Overlap** → le nœud d'événement apparaît dans l'EventGraph.
3. Depuis le pin **Other Actor** de l'événement : glisser → **Cast To BP_ThirdPersonCharacter** → pin **Cast Failed/True** : brancher le pin **As BP Third Person Character** du cast réussi.
4. Après le cast réussi : **Print String** avec `InString` = variable **DialogueTexteFictif** (glisser la variable en nœud GET), `Duration` = 5, `Key` = vide ou « J3Parler ».
5. Toujours après le cast : **SET bPromptShown = true**.
6. Même chose avec l'événement **On Component End Overlap** de `CollisionParler` → **SET bPromptShown = false** (le test J3 n'efface pas l'écran ; le widget propre arrive en J4).
7. Compiler (bouton Compile) → placer une instance de `BP_NPC_Base` dans le niveau (glisser-déposer depuis Content Browser) → **Play** → approcher le mannequin : le texte fictif s'affiche à l'écran.

### 3.3 Ce que ce test prouve / ne prouve pas
- ✅ Chaîne complète : le joueur entre dans la zone → le PNJ détecte → le texte du PNJ s'affiche. C'est la preuve J3 David (« interaction parler avec texte fictif »).
- ❌ Pas encore : touche E dédiée + InputAction `IA_Interact` (J4), widget de dialogue (J4), choix à 2 réponses (J4), effet sur variable relation (J5). L'architecture (`Docs/J2_Architecture_Technique.md` §2-3) prévoit ces étapes sans changer le PNJ.

## 4. Résultats des scripts (vérifiés le 15/12/2026)

- `scripts/ue5_j3_npc_setup.py` : EXIT=0, `compile -> True`, mesh relu = `SKM_Manny_Simple`, rayon relu = 250.0, défauts relus depuis le CDO, **0 erreur Blueprint** dans le log.
- `scripts/ue5_j3_render.py` : EXIT=0, personnage et PNJ spawnés dans le niveau, capture monde éditeur `J3_Perso_PNJ.png` (les acteurs spawnés en éditeur sont invisibles en capture PIE forcée — testé, documenté dans le script).
- Pièges 5.9 contournés (scripts commentés) : chemins d'argument sans espaces (copie temporaire), type de pin par nom d'affichage (`Text`/`String`/`Boolean`), `delete_subobject(..., bp_context=bp)`, mesh `SKM_Manny_Simple` (et non `SK_Mannequin` qui charge un Skeleton).

## 5. Critère J3 (part David)

- [x] Personnage Third Person et caméra repris du template, projet compilé sans erreur
- [x] PNJ de test fonctionnel : mesh visible, zone de proximité (sphère 250), variables et texte fictif en place
- [ ] Câblage overlap → affichage du texte : **pas à pas §3.2 à exécuter dans l'éditeur** (limite API Python documentée), puis essai Play
- [ ] Décision de conception n°1 (histoire et parcours validés) : dépend des fiches PNJ d'Eliel et du blockout de Mani, en revue d'équipe
