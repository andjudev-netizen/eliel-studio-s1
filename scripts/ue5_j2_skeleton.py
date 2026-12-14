"""J2 skeleton (David): cree les dossiers Gameplay + assets de base J3.

A executer dans l'editeur UE5 (fenetre Python) ou via UnrealEditor-Cmd :
  UnrealEditor-Cmd EPS_Game.uproject -ExecutePythonScript=<chemin_absolu_du_script>

Cree (si absents) et SAUVEGARDE sur disque :
  /Game/Gameplay/Systems, /Game/Gameplay/UI, /Game/Gameplay/Data   (dossiers)
  /Game/Gameplay/BP_NPC_Base        (Actor Blueprint vide, squelette J3)
BPI_Interactable n'est PAS cree par ce script : limite API Python UE 5.9
(propriete de type interface inaccessible) -> creation manuelle en J3, voir plus bas.
Idempotent : ne recree pas un asset existant. Verifie chaque asset par rechargement.
"""
import unreal

BASE = "/Game/Gameplay"
tools = unreal.AssetToolsHelpers.get_asset_tools()
editor_lib = unreal.EditorAssetLibrary


def log(msg):
    unreal.log_warning("EPS_J2_SKELETON " + msg)


def save_and_verify(path):
    editor_lib.save_asset(path, only_if_is_dirty=False)
    ok = editor_lib.does_asset_exist(path) and editor_lib.load_asset(path) is not None
    log("saved+verified " + path + " -> " + str(ok))
    return ok


for folder in [BASE, BASE + "/Systems", BASE + "/UI", BASE + "/Data"]:
    if not editor_lib.does_directory_exist(folder):
        editor_lib.make_directory(folder)
        log("folder created: " + folder)

# --- Interface : NON creee par script (limitation UE 5.9 Python) ---
# Constate le 14/12/2026 : BlueprintFactory n'expose pas la propriete de type
# interface en Python (set_editor_property('blueprint_type'/'type') -> "Failed to find
# property"), l'asset cree serait un Blueprint normal - trompeur, donc on ne le cree pas.
# Creation manuelle J3 (30 s, editeur) : Content/Gameplay > clic droit > Blueprint Interface
# nomme BPI_Interactable, puis fonctions Interact(PlayerPawn), GetInteractionText, CanInteract.
log("SKIP BPI_Interactable: a creer manuellement en J3 (Blueprint Interface, voir commentaire script)")

# --- BP_NPC_Base (Actor) ---
npc_path = BASE + "/BP_NPC_Base"
if editor_lib.does_asset_exist(npc_path):
    log("exists: " + npc_path)
else:
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", unreal.Actor)
    asset = tools.create_asset("BP_NPC_Base", BASE, unreal.Blueprint, factory)
    log("npc bp created: " + str(asset is not None))
    if asset is not None:
        save_and_verify(npc_path)

log("DONE")
