"""J4 build (David): BP_GameState_S1 + BP_GameMode_S1 + dialogue 2 choix sur BP_NPC_Base.

A executer via UnrealEditor-Cmd (copie temporaire, chemin sans espaces) :
  UnrealEditor-Cmd EPS_Game.uproject -ExecutePythonScript=<script> -unattended -nosplash

Realise et teste le 16/12/2026 (EXIT=0, compiles True, 0 erreur Blueprint finale) :
  A. BP_GameState_S1 (parent GameStateBase) : TempsHeureJeu=8.0, Argent=500,
     Relation_Ami=0, Relation_Mere=0, bChoixBACReussi, bChoixSortie.
  B. BP_GameMode_S1 (parent BP_ThirdPersonGameMode) : GameStateClass = BP_GameState_S1.
     (Defaut projet regle dans Config/DefaultEngine.ini : GlobalDefaultGameMode.)
  C. BP_NPC_Base : apres le PrintString J3 existant ->
     PrintString des choix "[E] Oui... [R] Pas encore vu..." -> SET bPromptShown=true ;
     Tick -> BranchE/R (Condition = AND(bPromptShown, entree A libre)) -> reponses ->
     SET bPromptShown=false. Les entrees A des AND attendent les verification
     de touches IsInputKeyDown : leur pin Target (PlayerController) refuse toute
     connexion via l'API Python 5.9 (pin cachee) - cablage GUI documente dans
     Docs/J4_Variables_Dialogue.md (2 drags dans l'editeur).
  D. IA_Interact (E) et IA_Choix2 (R) crees dans /Game/Input/Actions et mappes
     dans IMC_Default (map_key + tableau mappings explicite) pour la voie
     Enhanced Input future ; les noeuds IA ne sont pas crees en Cmd (palette
     EnhancedInput non exposee en 5.9 - teste, limite documentee).
ATTENTION : a executer une fois sur des assets vierges de ces ajouts
(les creations de noeuds ne sont pas dedupliquees).
"""
import unreal

BEL = unreal.BlueprintEditorLibrary
ELIB = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()


def log(m):
    unreal.log_warning("EPS_J4BUILD " + m)


def pin_connect(src_node, src_kind, dst_node, dst_name):
    try:
        src = BEL.find_then_pin(src_node) if src_kind == "then" else BEL.find_output_pin(src_node, src_kind)
        dst = BEL.find_input_pin(dst_node, dst_name)
        r = src.try_create_connection(dst)
        log("connect " + src_kind + "->" + dst_name + " = " + str(r))
        return r
    except Exception as e:
        log("connect FAIL: " + str(e)[:160])
        return False


def set_pin(node, pin_name, value):
    try:
        p = BEL.find_input_pin(node, pin_name)
        if p:
            p.set_pin_value(value)
            log("set_pin " + pin_name + " relu=" + str(p.get_pin_value())[:60])
            return True
    except Exception as e:
        log("set_pin FAIL: " + str(e)[:160])
    return False


# ---------- A. BP_GameState_S1 ----------
gs_path = "/Game/Gameplay/BP_GameState_S1"
gs = ELIB.load_asset(gs_path) if ELIB.does_asset_exist(gs_path) else BEL.create_blueprint_asset_with_parent(gs_path, unreal.GameStateBase)
mine = BEL.list_member_variable_names(gs)
for vname, cat in (("TempsHeureJeu", "Float"), ("Argent", "Integer"), ("Relation_Ami", "Integer"), ("Relation_Mere", "Integer"), ("bChoixBACReussi", "Boolean"), ("bChoixSortie", "Boolean")):
    if vname not in mine:
        BEL.add_member_variable(gs, vname, BEL.pin_type_from_text(cat))
BEL.compile_blueprint(gs)
cdo = BEL.generated_class(gs).get_default_object()
for prop, val in (("temps_heure_jeu", 8.0), ("argent", 500), ("relation_ami", 0), ("relation_mere", 0)):
    cdo.set_editor_property(prop, val)
ELIB.save_asset(gs_path, only_if_is_dirty=False)
log("GameState OK defaults temps=" + str(cdo.get_editor_property("temps_heure_jeu")) + " argent=" + str(cdo.get_editor_property("argent")))

# ---------- B. BP_GameMode_S1 ----------
tpl_cls = BEL.generated_class(ELIB.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"))
gm_path = "/Game/Gameplay/BP_GameMode_S1"
gm = ELIB.load_asset(gm_path) if ELIB.does_asset_exist(gm_path) else BEL.create_blueprint_asset_with_parent(gm_path, tpl_cls)
gcdo = BEL.generated_class(gm).get_default_object()
gcdo.set_editor_property("game_state_class", BEL.generated_class(gs))
log("GameMode compile -> " + str(BEL.compile_blueprint(gm)))
ELIB.save_asset(gm_path, only_if_is_dirty=False)

# ---------- C1. IA_Interact / IA_Choix2 + mapping IMC_Default ----------
def ensure_ia(name):
    p = "/Game/Input/Actions/" + name
    if ELIB.does_asset_exist(p):
        return ELIB.load_asset(p)
    ia = TOOLS.create_asset(name, "/Game/Input/Actions", unreal.InputAction, None)
    if ia:
        ELIB.save_asset(p, only_if_is_dirty=False)
    return ia


def make_key(name):
    k = unreal.Key()
    k.set_editor_property("key_name", name)
    return k


imc = ELIB.load_asset("/Game/Input/IMC_Default")
maps = list(imc.get_editor_property("mappings"))
for ia_name, kn in (("IA_Interact", "E"), ("IA_Choix2", "R")):
    ia = ensure_ia(ia_name)
    m = imc.map_key(ia, make_key(kn))
    if m not in maps:
        maps.append(m)
    log("mapping " + ia_name + " -> touche " + kn)
imc.set_editor_property("mappings", maps)
ELIB.save_asset("/Game/Input/IMC_Default", only_if_is_dirty=False)
log("IMC mappings=" + str(len(imc.get_editor_property("mappings"))))

# ---------- C2. Dialogue sur BP_NPC_Base (chaines apres le PrintString J3) ----------
bp = ELIB.load_asset("/Game/Gameplay/BP_NPC_Base")
graph = BEL.find_event_graph(bp)
p1 = unreal.load_object(None, "/Game/Gameplay/BP_NPC_Base.BP_NPC_Base:EventGraph.K2Node_CallFunction_0")

p2 = BEL.create_node_from_reference(graph, "KismetSystemLibrary.PrintString", unreal.Vector2D(700, 200))
pin_connect(p1, "then", p2, "execute")
set_pin(p2, "InString", "[E] Oui, je suis admis !    [R] Pas encore vu...")

settrue = BEL.create_node_from_reference(graph, "set self.bPromptShown", unreal.Vector2D(1000, 200))
pin_connect(p2, "then", settrue, "execute")
set_pin(settrue, "bPromptShown", "true")

tick = BEL.add_event_override(bp, "ReceiveTick", unreal.IntPoint(0, 500))


def make_choice(y, resp_text):
    branch = BEL.create_node_from_reference(graph, "|IfThenElse", unreal.Vector2D(600, y))
    andn = BEL.create_node_from_reference(graph, "KismetMathLibrary.BooleanAND", unreal.Vector2D(550, y + 120))
    vg = BEL.create_node_from_reference(graph, "self.bPromptShown", unreal.Vector2D(300, y + 150))
    resp = BEL.create_node_from_reference(graph, "KismetSystemLibrary.PrintString", unreal.Vector2D(900, y))
    set_pin(resp, "InString", resp_text)
    if vg and andn:
        pin_connect(vg, "bPromptShown", andn, "B")
    if andn and branch:
        pin_connect(andn, "ReturnValue", branch, "Condition")
    if tick and branch:
        pin_connect(tick, "then", branch, "execute")
    if branch and resp:
        pin_connect(branch, "then", resp, "execute")
    sn = BEL.create_node_from_reference(graph, "set self.bPromptShown", unreal.Vector2D(1200, y))
    if resp and sn:
        pin_connect(resp, "then", sn, "execute")
        set_pin(sn, "bPromptShown", "false")
    return branch


make_choice(400, "Ami: Super ! On fete ca ce soir !")
make_choice(800, "Ami: Ca va venir, courage. On attend les resultats ensemble.")

log("compile NPC -> " + str(BEL.compile_blueprint(bp)))
ELIB.save_asset("/Game/Gameplay/BP_NPC_Base", only_if_is_dirty=False)
log("saved DONE")
