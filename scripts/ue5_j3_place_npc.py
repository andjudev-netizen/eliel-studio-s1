"""J3 placement (David): PNJ_Ami_J3 bien place dans Lvl_ThirdPerson + sauvegarde.

Corrige le bug du 15/12/2026 : l'instance etait a (-500,-200,90), enfoncee
dans la rampe ouest. Place correcte verifiee par rendu (J3_Placement_Check.png) :
  - sol plat au pied de la rampe ouest : (-950, 0, 0), pieds au sol (z=0)
  - sphère CollisionParler remontee a z=90 (hauteur de taille) dans le BP
Methode qui persiste en mode commande (testee) : detruire l'ancienne instance,
spawner la nouvelle, EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
(save_current_level renvoie False en Cmd ; set_actor_location seul ne salit
pas le package OFPA). Fermer l'editeur GUI avant execution (verrou projet).
"""
import unreal

BEL = unreal.BlueprintEditorLibrary
ELIB = unreal.EditorAssetLibrary


def log(m):
    unreal.log_warning("EPS_J3_PLACE " + m)


# Sphere a hauteur de taille dans le BP
bp = ELIB.load_asset("/Game/Gameplay/BP_NPC_Base")
comp = unreal.load_object(None, "/Game/Gameplay/BP_NPC_Base.BP_NPC_Base_C:CollisionParler_GEN_VARIABLE")
if comp:
    comp.set_editor_property("relative_location", unreal.Vector(0, 0, 90))
    log("CollisionParler z=90 relu=" + str(comp.get_editor_property("relative_location")))
    BEL.compile_blueprint(bp)
    ELIB.save_asset("/Game/Gameplay/BP_NPC_Base", only_if_is_dirty=False)

unreal.EditorLevelLibrary.load_level("/Game/ThirdPerson/Lvl_ThirdPerson")
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in [a for a in sub.get_all_level_actors() if a.get_actor_label() == "PNJ_Ami_J3"]:
    sub.destroy_actor(a)
    log("ancien PNJ_Ami_J3 supprime loc=" + str(a.get_actor_location()))

npc_cls = BEL.generated_class(ELIB.load_asset("/Game/Gameplay/BP_NPC_Base"))
npc = sub.spawn_actor_from_class(npc_cls, unreal.Vector(-950, 0, 0), unreal.Rotator(pitch=0, yaw=0, roll=0))
npc.set_actor_label("PNJ_Ami_J3")
log("spawned loc=" + str(npc.get_actor_location()))
log("save_dirty_packages -> " + str(unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)))
log("DONE")
