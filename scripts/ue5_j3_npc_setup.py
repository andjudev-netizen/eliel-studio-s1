"""J3 setup PNJ (David): variables + composants + mesh + defauts de BP_NPC_Base.

A executer via UnrealEditor-Cmd (chemin script SANS espaces dans l'argument
-ExecutePythonScript, sinon UE tronque le chemin ; copie temporaire OK) :
  UnrealEditor-Cmd EPS_Game.uproject -ExecutePythonScript=<script> -unattended -nosplash

Idempotent. Version finale testee le 15/12/2026 (EXIT=0, compile True).
Pieges UE 5.9 Python contournes (constates pendant les tests) :
  - get_components_by_class sur le CDO renvoie 0 pour les composants SCS :
    detection des composants via export_text des SubobjectDataHandles.
  - delete_subobject(context_handle, subobject_to_delete, bp_context=bp) requis.
  - "/Game/Characters/Mannequins/Meshes/SK_Mannequin" charge un Skeleton :
    le SkeletalMesh a utiliser est SKM_Manny_Simple (plus leger).
Realise : variables NPC_DisplayName (Text), DialogueTexteFictif (String),
bPromptShown (Boolean) ; composants uniques CollisionParler (Sphere, r=250)
et MeshPNJ (SKM_Manny_Simple) ; defauts CDO (nom + texte fictif J3) ; compile + save.
Non realise par script (limite API Python UE 5.9, voir Docs/J3_Interaction_Parler.md) :
  graphe overlap->prompt et BPI_Interactable -> cablage manuel editeur documente.
"""
import unreal

BEL = unreal.BlueprintEditorLibrary
ELIB = unreal.EditorAssetLibrary
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
PATH = "/Game/Gameplay/BP_NPC_Base"


def log(m):
    unreal.log_warning("EPS_J3_SETUP " + m)


bp = ELIB.load_asset(PATH)
assert bp is not None, "BP_NPC_Base introuvable"


def infos():
    out = []
    for h in SDS.k2_gather_subobject_data_for_blueprint(bp):
        out.append((h, SDS.k2_find_subobject_data_from_handle(h).export_text()))
    return out


def add_component(cls, new_name):
    handles = SDS.k2_gather_subobject_data_for_blueprint(bp)
    params = unreal.AddNewSubobjectParams()
    params.set_editor_property("blueprint_context", bp)
    params.set_editor_property("parent_handle", handles[0])
    params.set_editor_property("new_class", cls)
    handle, fail = SDS.add_new_subobject(params)
    if handle:
        SDS.rename_subobject(handle, new_name)
        BEL.compile_blueprint(bp)
    return handle


# --- Variables ---
mine = BEL.list_member_variable_names(bp)
for vname, cat in (("NPC_DisplayName", "Text"), ("DialogueTexteFictif", "String"), ("bPromptShown", "Boolean")):
    if vname in mine:
        log("var exists: " + vname)
    else:
        log("add var " + vname + " -> " + str(BEL.add_member_variable(bp, vname, BEL.pin_type_from_text(cat))))

# --- Doublons anonymes eventuels ---
for handle, txt in list(infos()):
    if ("SkeletalMesh_GEN_VARIABLE" in txt and "MeshPNJ" not in txt) or ("Sphere_GEN_VARIABLE" in txt and "CollisionParler" not in txt):
        SDS.delete_subobject(infos()[0][0], handle, bp_context=bp)
        log("deleted duplicate: " + ("SkeletalMesh" if "SkeletalMesh" in txt else "Sphere"))
BEL.compile_blueprint(bp)

# --- Composants nommes manquants ---
txt_all = " ".join(t for _, t in infos())
if "CollisionParler" not in txt_all:
    log("add CollisionParler -> " + str(bool(add_component(unreal.SphereComponent, "CollisionParler"))))
if "MeshPNJ" not in txt_all:
    log("add MeshPNJ -> " + str(bool(add_component(unreal.SkeletalMeshComponent, "MeshPNJ"))))

# --- Mesh + rayon ---
mesh = ELIB.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
log("mesh SKM_Manny_Simple class=" + str(mesh.get_class().get_name() if mesh else None))
for handle, txt in infos():
    if "MeshPNJ_GEN_VARIABLE" in txt:
        obj = unreal.load_object(None, "/Game/Gameplay/BP_NPC_Base.BP_NPC_Base_C:MeshPNJ_GEN_VARIABLE")
        if obj and mesh:
            obj.set_editor_property("skeletal_mesh", mesh)
            log("MeshPNJ.skeletal_mesh relu=" + str(obj.get_editor_property("skeletal_mesh")))
    if "CollisionParler_GEN_VARIABLE" in txt:
        obj = unreal.load_object(None, "/Game/Gameplay/BP_NPC_Base.BP_NPC_Base_C:CollisionParler_GEN_VARIABLE")
        if obj:
            obj.set_editor_property("sphere_radius", 250.0)
            log("CollisionParler rayon relu=" + str(obj.get_editor_property("sphere_radius")))

# --- Defauts CDO ---
cdo = BEL.generated_class(bp).get_default_object()
for prop, val in (("npc_display_name", "Ami du BAC (PNJ test J3)"),
                  ("dialogue_texte_fictif", "Alors, tu as trouve ton nom sur la liste ? [J3 texte fictif - a remplacer par le dialogue J4]")):
    try:
        cdo.set_editor_property(prop, val)
        log("default " + prop + " relu=" + str(cdo.get_editor_property(prop))[:80])
    except Exception as e:
        log("default " + prop + " FAIL: " + str(e)[:150])

log("compile -> " + str(BEL.compile_blueprint(bp)))
ELIB.save_asset(PATH, only_if_is_dirty=False)
log("saved. subobjects=" + str(len(infos())) + " (attendu 4: CDO, SceneRoot, MeshPNJ, CollisionParler)")
log("DONE")
