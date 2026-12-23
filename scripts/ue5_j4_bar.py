"""J4 barre de relation (David): WBP_RelationBar + WidgetComponent3D sur BP_NPC_Base.

A executer via UnrealEditor-Cmd (copie temporaire, chemin sans espaces),
editeur GUI ferme :
  UnrealEditor-Cmd EPS_Game.uproject -ExecutePythonScript=<script> -unattended -nosplash

Realise (teste le 23/12/2026, compile True) :
  - WBP_RelationBar (WidgetBlueprint vide, compile) dans Content/Gameplay/UI
  - Composant BarreRelation (WidgetComponent) sur BP_NPC_Base a z=210,
    widget_class = WBP_RelationBar
Limite constatee : WidgetTree est protege en Python 5.9 (lecture/ecriture
refusees) -> le contenu (ProgressBar + TextBlock) et la logique de couleur
se posent en drag dans le Designer/Graphe de l'editeur. Specification et
pas-a-pas : Docs/J4_Variables_Dialogue.md section barre de relation.
Couleurs (demande David) : relation negative (choix blessant) = rouge,
0 = jaune a moitie, positive = vert qui se remplit.
"""
import unreal

BEL = unreal.BlueprintEditorLibrary
ELIB = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)


def log(m):
    unreal.log_warning("EPS_J4BAR " + m)


wb_path = "/Game/Gameplay/UI/WBP_RelationBar"
if ELIB.does_asset_exist(wb_path):
    wb = ELIB.load_asset(wb_path)
else:
    factory = unreal.WidgetBlueprintFactory()
    factory.set_editor_property("parent_class", unreal.UserWidget)
    wb = TOOLS.create_asset("WBP_RelationBar", "/Game/Gameplay/UI", unreal.WidgetBlueprint, factory)
log("WBP=" + str(wb is not None) + " compile=" + str(BEL.compile_blueprint(wb)))
ELIB.save_asset(wb_path, only_if_is_dirty=False)

bp = ELIB.load_asset("/Game/Gameplay/BP_NPC_Base")
txt_all = " ".join(SDS.k2_find_subobject_data_from_handle(h).export_text() for h in SDS.k2_gather_subobject_data_for_blueprint(bp))
if "BarreRelation" not in txt_all:
    handles = SDS.k2_gather_subobject_data_for_blueprint(bp)
    params = unreal.AddNewSubobjectParams()
    params.set_editor_property("blueprint_context", bp)
    params.set_editor_property("parent_handle", handles[0])
    params.set_editor_property("new_class", unreal.WidgetComponent)
    handle, fail = SDS.add_new_subobject(params)
    if handle:
        SDS.rename_subobject(handle, "BarreRelation")
        BEL.compile_blueprint(bp)
    log("WidgetComponent ajoute=" + str(bool(handle)))
comp = unreal.load_object(None, "/Game/Gameplay/BP_NPC_Base.BP_NPC_Base_C:BarreRelation_GEN_VARIABLE")
if comp:
    comp.set_editor_property("relative_location", unreal.Vector(0, 0, 210))
    comp.set_editor_property("widget_class", BEL.generated_class(wb))
    log("comp z=" + str(comp.get_editor_property("relative_location")) + " classe=" + str(comp.get_editor_property("widget_class")))
log("compile NPC -> " + str(BEL.compile_blueprint(bp)))
ELIB.save_asset("/Game/Gameplay/BP_NPC_Base", only_if_is_dirty=False)
log("saved DONE")
