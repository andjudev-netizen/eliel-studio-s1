"""J3 placement (David): instance BP_NPC_Base dans Lvl_ThirdPerson + sauvegarde niveau.

A executer via UnrealEditor-Cmd (copie temporaire, chemin sans espaces).
Place le PNJ "Ami du BAC" au sol devant la plateforme (-500,-200,90),
le sauvegarde DANS le niveau de depart : Play dans l'editeur -> marcher
vers le mannequin -> overlap -> PrintString du texte fictif.
"""
import unreal

BEL = unreal.BlueprintEditorLibrary


def log(m):
    unreal.log_warning("EPS_J3_PLACE " + m)


unreal.EditorLevelLibrary.load_level("/Game/ThirdPerson/Lvl_ThirdPerson")
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
existing = [a for a in sub.get_all_level_actors() if a.get_actor_label() == "PNJ_Ami_J3"]
if existing:
    npc = existing[0]
    log("PNJ_Ami_J3 deja present loc=" + str(npc.get_actor_location()))
else:
    npc_cls = BEL.generated_class(unreal.EditorAssetLibrary.load_asset("/Game/Gameplay/BP_NPC_Base"))
    npc = sub.spawn_actor_from_class(npc_cls, unreal.Vector(-500, -200, 90), unreal.Rotator(pitch=0, yaw=90, roll=0))
    npc.set_actor_label("PNJ_Ami_J3")
    log("spawned loc=" + str(npc.get_actor_location()))
# World Partition (OFPA) : save_current_level() renvoie False en mode commande ;
# la sauvegarde qui fonctionne est save_dirty_packages(True, True) - verifie le 15/12/2026.
ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
log("save_dirty_packages -> " + str(ok))
log("DONE")
