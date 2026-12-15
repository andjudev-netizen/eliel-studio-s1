"""J3 cablage FINAL (David): graphe BP_NPC_Base overlap -> PrintString(variable).

A executer via UnrealEditor-Cmd (copie temporaire, chemin sans espaces) :
  UnrealEditor-Cmd EPS_Game.uproject -ExecutePythonScript=<script> -unattended -nosplash

Sequence validatee le 15/12/2026 (EXIT=0, compile True, 0 erreur Blueprint) :
  1. Evenement ReceiveActorBeginOverlap : BEL.add_event_override(bp, nom, IntPoint)
  2. Noeud PrintString : BEL.create_node_from_reference(graph, "KismetSystemLibrary.PrintString", pos)
     (format de reference decouvert via BEL.find_node_references le 15/12/2026)
  3. Noeud VariableGet : create_node_from_reference(graph, "self.DialogueTexteFictif", pos)
  4. Exec : BEL.find_then_pin(evenement).try_create_connection(BEL.find_input_pin(print, "execute")) -> True
  5. Data : BEL.find_output_pin(varget, "DialogueTexteFictif").try_create_connection(
        BEL.find_input_pin(print, "InString")) -> True
  6. Compile + sauvegarde BP_NPC_Base
ATTENTION : a executer UNE fois sur un BP vierge de noeuds. Un second passage
creerait des noeuds en double (supprimer les noeuds J3 dans l'editeur avant).
"""
import unreal

BEL = unreal.BlueprintEditorLibrary
ELIB = unreal.EditorAssetLibrary
PATH = "/Game/Gameplay/BP_NPC_Base"


def log(m):
    unreal.log_warning("EPS_J3_WIRE " + m)


bp = ELIB.load_asset(PATH)
graph = BEL.find_event_graph(bp)

ev = BEL.add_event_override(bp, "ReceiveActorBeginOverlap", unreal.IntPoint(0, 0))
log("overlap event: " + str(ev))

pnode = BEL.create_node_from_reference(graph, "KismetSystemLibrary.PrintString", unreal.Vector2D(400, 0))
log("PrintString node: " + str(pnode))

vnode = BEL.create_node_from_reference(graph, "self.DialogueTexteFictif", unreal.Vector2D(150, 150))
log("VariableGet node: " + str(vnode))

log("exec connect: " + str(BEL.find_then_pin(ev).try_create_connection(BEL.find_input_pin(pnode, "execute"))))
log("data connect: " + str(BEL.find_output_pin(vnode, "DialogueTexteFictif").try_create_connection(BEL.find_input_pin(pnode, "InString"))))

log("compile -> " + str(BEL.compile_blueprint(bp)))
ELIB.save_asset(PATH, only_if_is_dirty=False)
log("saved DONE")
