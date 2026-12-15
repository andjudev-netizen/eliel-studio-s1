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

## 3. Câblage « parler » — FAIT par script (15/12/2026, vérifié)

Après exploration de l'API (8+ passages éditeur), le câblage a été **entièrement généré par `scripts/ue5_j3_wire.py`** et vérifié dans les logs :
- Événement `ReceiveActorBeginOverlap` créé (`add_event_override` + `IntPoint`)
- Nœud **Print String** créé via `create_node_from_reference(graph, "KismetSystemLibrary.PrintString", pos)` — format de référence découvert via `find_node_references` sur le template (`reference: 'KismetSystemLibrary.PrintString'`)
- Nœud **VariableGet** `self.DialogueTexteFictif` créé de la même façon (`reference: 'self.DialogueTexteFictif'`)
- Connexions : exec événement→PrintString = **True** (`find_then_pin` → `find_input_pin("execute")`) ; data variable→`InString` = **True** (`find_output_pin` → `find_input_pin("InString")`)
- Compilation : **True, 0 erreur Blueprint** ; `BP_NPC_Base` sauvegardé

Placement : `scripts/ue5_j3_place_npc.py` a posé l'instance **PNJ_Ami_J3** dans `Lvl_ThirdPerson` et sauvegardé le niveau OFPA (`save_dirty_packages(True,True) -> True` ; `save_current_level` renvoie False en mode commande). **Bug corrigé le 15/12/2026** : la première pose (-500,-200,90) enfonçait le mannequin dans la rampe ouest ; pose finale vérifiée par rendu (`Docs/J2_Renders/J3_Placement_Check.png`) : sol plat au pied de la rampe ouest **(-950, 0, 0)**, pieds au sol, sphère `CollisionParler` remontée à z=90 (hauteur de taille).

### 3.1 Test runtime restant (David, 2 minutes dans l'éditeur ouvert)
1. **Play** → marcher vers le mannequin au sol devant la plateforme → le texte fictif doit s'afficher en haut de l'écran (Print String).
2. Cocher : `[ ]` texte affiché à l'approche du PNJ `[ ]` déplacement/caméra OK.

### 3.2 Ce que ce test prouve / ne prouve pas
- ✅ Chaîne complète câblée et compilée : overlap du joueur → le PNJ affiche son texte (variable). Preuve J3 David (« interaction parler avec texte fictif »), vérification statique par logs ; le Play ci-dessus est la confirmation runtime.
- ❌ Pas encore : Cast du joueur (tout overlap déclenche en v1), touche E + `IA_Interact` (J4), création de `BPI_Interactable` (l'API Python ne permet toujours pas de créer une Blueprint Interface — création manuelle 1 min en J4 : Content Browser → clic droit → Blueprint Interface), widget de dialogue (J4), choix à 2 réponses (J4), effet relation +1 (J5).

## 4. Résultats des scripts (vérifiés le 15/12/2026)

- `scripts/ue5_j3_npc_setup.py` : EXIT=0, `compile -> True`, mesh relu = `SKM_Manny_Simple`, rayon relu = 250.0, défauts relus depuis le CDO, **0 erreur Blueprint** dans le log.
- `scripts/ue5_j3_render.py` : EXIT=0, personnage et PNJ spawnés dans le niveau, capture monde éditeur `J3_Perso_PNJ.png` (les acteurs spawnés en éditeur sont invisibles en capture PIE forcée — testé, documenté dans le script).
- `scripts/ue5_j3_wire.py` : EXIT=0, connexions exec et data = True, `compile -> True`, 0 erreur Blueprint, graphe sauvegardé.
- `scripts/ue5_j3_place_npc.py` : EXIT=0, PNJ_Ami_J3 re-spawné à (-950,0,0) au pied de la rampe ouest (ancien package OFPA supprimé, nouveau créé), `save_dirty_packages -> True`, sphère relue à z=90 — placement vérifié visuellement (`J3_Placement_Check.png`).
- Pièges 5.9 contournés (scripts commentés) : chemins d'argument sans espaces (copie temporaire), type de pin par nom d'affichage (`Text`/`String`/`Boolean`), `delete_subobject(..., bp_context=bp)`, mesh `SKM_Manny_Simple` (et non `SK_Mannequin` qui charge un Skeleton).

## 5. Critère J3 (part David)

- [x] Personnage Third Person et caméra repris du template, projet compilé sans erreur
- [x] PNJ de test fonctionnel : mesh visible, zone de proximité (sphère 250), variables et texte fictif en place
- [x] Câblage overlap → affichage du texte : généré par `scripts/ue5_j3_wire.py` (connexions vérifiées True, compile sans erreur) + PNJ placé et sauvegardé dans le niveau (`scripts/ue5_j3_place_npc.py`)
- [ ] Essai Play dans l'éditeur (David) : confirmer runtime le texte affiché à l'approche — 2 minutes, §3.1
- [ ] Décision de conception n°1 (histoire et parcours validés) : dépend des fiches PNJ d'Eliel et du blockout de Mani, en revue d'équipe
