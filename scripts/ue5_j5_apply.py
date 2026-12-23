"""J4/J5 apply (David): corrige BarreRelation, organise BP_GameState_S1,
ajoute OnRelationChanged / fonctions J5 / bChoixFait, et verifie le chainage
BranchE -> BranchR dans BP_NPC_Base.

Idempotent. A executer via UnrealEditor-Cmd (editeur GUI ferme) :
  UnrealEditor-Cmd EPS_Game.uproject -ExecutePythonScript=<script> -unattended -nosplash
"""
import unreal

BEL = unreal.BlueprintEditorLibrary
ELIB = unreal.EditorAssetLibrary


def log(m):
    unreal.log_warning("EPS_J5APPLY " + m)


def safe_call(label, fn):
    try:
        res = fn()
        log(f"{label} -> {res}")
        return res
    except Exception as e:
        log(f"{label} WARN: {str(e)[:200]}")
        return None


def linked_names(pin):
    try:
        return [f"{lp.get_owning_node().get_name()}.{lp.get_pin_name()}" for lp in pin.list_connected_pins()]
    except Exception as e:
        return [f"err:{str(e)[:60]}"]


# ============================================================
# 1. BP_GameState_S1 : categories, tooltips, dispatcher, fonctions J5
# ============================================================
gs_path = "/Game/Gameplay/BP_GameState_S1"
gs = ELIB.load_asset(gs_path)
assert gs is not None, "BP_GameState_S1 introuvable"

var_meta = {
    "TempsHeureJeu": ("Temps", "Heure de jeu (0..24), demarre a 8.0. Regle validee: 1 jour = 45 min reelles (24/2700 h/s)."),
    "Argent": ("Economie", "Solde joueur en FCFA (defaut 3000, plancher 0 en S1)."),
    "Relation_Ami": ("Relations", "Score relation Ami (-3..+3). 0=jaune 50%, <0=rouge, >0=vert."),
    "Relation_Mere": ("Relations", "Score relation Mere (-3..+3)."),
    "bChoixBACReussi": ("Choix", "True lorsque le joueur confirme son nom / sa reussite au BAC."),
    "bChoixSortie": ("Choix", "True si le joueur choisit de sortir feter le BAC le soir (scene 2)."),
}
gs_vars = [str(v) for v in BEL.list_member_variable_names(gs) if not str(v).startswith("/Script")]
for vname, (cat, tip) in var_meta.items():
    if vname in gs_vars:
        safe_call(f"GS cat {vname}", lambda vn=vname, c=cat: BEL.set_blueprint_variable_category(gs, vn, c))
        safe_call(f"GS tip {vname}", lambda vn=vname, t=tip: BEL.set_blueprint_variable_tooltip(gs, vn, t))

# Event Dispatcher OnRelationChanged
existing_disp = [str(d) for d in safe_call("GS list_dispatchers", lambda: BEL.list_event_dispatchers(gs)) or []]
if "OnRelationChanged" not in existing_disp:
    safe_call("GS add OnRelationChanged", lambda: BEL.add_event_dispatcher(gs, "OnRelationChanged"))
else:
    log("OnRelationChanged already exists")

# Fonctions J5 (extraction fiable du champ 'name' depuis BlueprintFunctionInfo)
existing_funcs = []
for f in (BEL.list_functions(gs) or []):
    try:
        existing_funcs.append(str(f.get_editor_property("name")))
    except Exception:
        existing_funcs.append(str(f))
log("GS funcs before=" + str(existing_funcs))

for fname in ("AddRelationAmi", "AddRelationMere", "TrySpendArgent"):
    if fname not in existing_funcs:
        safe_call(f"GS add func {fname}", lambda fn=fname: BEL.add_function_graph(gs, fn))
    else:
        log(f"Func {fname} already exists")

log("GS compile -> " + str(BEL.compile_blueprint(gs)))
ELIB.save_asset(gs_path, only_if_is_dirty=False)
log("GS saved")

# ============================================================
# 2. BP_NPC_Base : BarreRelation Screen + size, bChoixFait, check BranchE/R
# ============================================================
npc_path = "/Game/Gameplay/BP_NPC_Base"
npc = ELIB.load_asset(npc_path)
assert npc is not None, "BP_NPC_Base introuvable"

npc_vars = [str(v) for v in BEL.list_member_variable_names(npc) if not str(v).startswith("/Script")]
if "bChoixFait" not in npc_vars:
    safe_call("NPC add bChoixFait", lambda: BEL.add_member_variable(npc, "bChoixFait", BEL.pin_type_from_text("Boolean")))
else:
    log("bChoixFait already exists")

npc_meta = {
    "NPC_DisplayName": ("NPC", "Nom affiche du PNJ."),
    "DialogueTexteFictif": ("Dialogue", "Texte temporaire affiche a l'overlap (S1)."),
    "bPromptShown": ("Dialogue", "True tant que les choix [E]/[R] sont affiches."),
    "bChoixFait": ("Dialogue", "Garde-fou J5 anti-rejeu: True une fois le choix consomme."),
}
for vname, (cat, tip) in npc_meta.items():
    safe_call(f"NPC cat {vname}", lambda vn=vname, c=cat: BEL.set_blueprint_variable_category(npc, vn, c))
    safe_call(f"NPC tip {vname}", lambda vn=vname, t=tip: BEL.set_blueprint_variable_tooltip(npc, vn, t))

# BarreRelation : WidgetSpace.SCREEN + taille compacte (220x56) + DrawAtDesiredSize
comp = unreal.load_object(None, "/Game/Gameplay/BP_NPC_Base.BP_NPC_Base_C:BarreRelation_GEN_VARIABLE")
if comp:
    safe_call("BarreRelation set_widget_space SCREEN", lambda: comp.set_widget_space(unreal.WidgetSpace.SCREEN))
    safe_call("BarreRelation set_draw_size 220x56", lambda: comp.set_draw_size(unreal.Vector2D(220.0, 56.0)))
    safe_call("BarreRelation set_draw_at_desired_size True", lambda: comp.set_draw_at_desired_size(True))
    comp.set_editor_property("relative_location", unreal.Vector(0, 0, 210))
    log("BarreRelation relu space=" + str(comp.get_widget_space()) + " size=" + str(comp.get_draw_size()) + " desired=" + str(comp.get_draw_at_desired_size()) + " z=" + str(comp.get_editor_property("relative_location").z))

# Inspecter et corriger le chainage ReceiveTick -> BranchE ; BranchE.else -> BranchR
b0 = unreal.load_object(None, "/Game/Gameplay/BP_NPC_Base.BP_NPC_Base:EventGraph.K2Node_IfThenElse_0")
b1 = unreal.load_object(None, "/Game/Gameplay/BP_NPC_Base.BP_NPC_Base:EventGraph.K2Node_IfThenElse_1")
ev0 = unreal.load_object(None, "/Game/Gameplay/BP_NPC_Base.BP_NPC_Base:EventGraph.K2Node_Event_0")
if ev0:
    tp = BEL.find_then_pin(ev0)
    if tp:
        log("Event_0 (Tick) then -> " + str(linked_names(tp)))

if b0 and b1:
    exec_b0 = BEL.find_execute_pin(b0)
    else_pin = BEL.find_else_pin(b0)
    exec_b1 = BEL.find_execute_pin(b1)
    if else_pin and exec_b1:
        b0_else_links = linked_names(else_pin)
        b1_exec_links = linked_names(exec_b1)
        log(f"BranchE.else -> {b0_else_links}")
        log(f"BranchR.exec -> {b1_exec_links}")
        # Retirer un eventuel lien direct Tick -> BranchR et brancher Tick -> BranchE
        if ev0 and exec_b0:
            tp = BEL.find_then_pin(ev0)
            if tp and any("K2Node_IfThenElse_1" in s for s in linked_names(tp)):
                safe_call("Break Tick->BranchR", lambda: tp.break_single_pin_link(exec_b1))
            if tp and not any("K2Node_IfThenElse_0" in s for s in linked_names(tp)):
                safe_call("Connect Tick->BranchE", lambda: tp.try_create_connection(exec_b0))
            log("FINAL Tick.then -> " + str(linked_names(tp)))
        if not any("K2Node_IfThenElse_1" in s for s in b0_else_links):
            safe_call("Connect BranchE.else->BranchR.exec", lambda: else_pin.try_create_connection(exec_b1))
        else:
            log("BranchE.else -> BranchR.execute ALREADY OK")
        log("FINAL BranchE.else -> " + str(linked_names(else_pin)))
        log("FINAL BranchR.exec -> " + str(linked_names(exec_b1)))

log("NPC compile -> " + str(BEL.compile_blueprint(npc)))
ELIB.save_asset(npc_path, only_if_is_dirty=False)
log("NPC saved DONE")
