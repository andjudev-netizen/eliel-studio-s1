"""J4 temps (David): BP_GameState_S1 limite a TempsHeureJeu + BP_GameMode_S1.

Regle VALIdee le 22/12/2026 : 1 journee de jeu = 45 min reelles
(24 h de jeu / 2700 s reelles ; 1 h de jeu = 112,5 s reelles).
A executer via UnrealEditor-Cmd (copie temporaire, chemin sans espaces) :
  UnrealEditor-Cmd EPS_Game.uproject -ExecutePythonScript=<script> -unattended -nosplash

Realise (teste le 22/12/2026, compile True) :
  - BP_GameState_S1 (GameStateBase) : TempsHeureJeu (Float, defaut 8.0), tick active
  - BP_GameMode_S1 (parent BP_ThirdPersonGameMode) : GameStateClass = BP_GameState_S1
    (defaut projet : Config/DefaultEngine.ini GlobalDefaultGameMode)
Non realise par script (limites API Python UE 5.9 constatees, voir
Docs/J4_Variables_Dialogue.md) : les noeuds operateurs + et x du graphe
d'avancement du temps ne se creent pas en mode commande (palette operateurs
non exposee, noeuds manuels non enregistres dans le graphe) -> graphe a
completer en drag GUI (5 noeuds, pas a pas dans la fiche J4).
Les autres variables (argent/relations/choix) restent EN ATTENTE de
validation d'Eliel : ne pas les recreer ici.
"""
import unreal

BEL = unreal.BlueprintEditorLibrary
ELIB = unreal.EditorAssetLibrary


def log(m):
    unreal.log_warning("EPS_J4TEMPS " + m)


gs_path = "/Game/Gameplay/BP_GameState_S1"
gs = ELIB.load_asset(gs_path) if ELIB.does_asset_exist(gs_path) else BEL.create_blueprint_asset_with_parent(gs_path, unreal.GameStateBase)
if "TempsHeureJeu" not in BEL.list_member_variable_names(gs):
    log("add TempsHeureJeu -> " + str(BEL.add_member_variable(gs, "TempsHeureJeu", BEL.pin_type_from_text("Float"))))
BEL.compile_blueprint(gs)
cdo = BEL.generated_class(gs).get_default_object()
cdo.set_editor_property("temps_heure_jeu", 8.0)
try:
    tc = cdo.get_editor_property("primary_actor_tick")
    tc.set_editor_property("start_with_tick_enabled", True)
    cdo.set_editor_property("primary_actor_tick", tc)
    log("tick enabled relu=" + str(cdo.get_editor_property("primary_actor_tick").get_editor_property("start_with_tick_enabled")))
except Exception as e:
    log("tick enable WARN: " + str(e)[:160])
ELIB.save_asset(gs_path, only_if_is_dirty=False)
log("GameState saved defaut=" + str(cdo.get_editor_property("temps_heure_jeu")))

tpl_cls = BEL.generated_class(ELIB.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"))
gm_path = "/Game/Gameplay/BP_GameMode_S1"
gm = ELIB.load_asset(gm_path) if ELIB.does_asset_exist(gm_path) else BEL.create_blueprint_asset_with_parent(gm_path, tpl_cls)
gcdo = BEL.generated_class(gm).get_default_object()
gcdo.set_editor_property("game_state_class", BEL.generated_class(gs))
log("GameMode compile -> " + str(BEL.compile_blueprint(gm)))
ELIB.save_asset(gm_path, only_if_is_dirty=False)
log("saved DONE")
