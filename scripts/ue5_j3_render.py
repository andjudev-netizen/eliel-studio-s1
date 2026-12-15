"""J3 render (David): personnage Third Person + PNJ test dans le niveau, capture UE5.9.

Transitoire : les acteurs spawnes ne sont JAMAIS sauvegarde dans le niveau.
Executer via UnrealEditor-Cmd (copie temporaire du script, chemin sans espaces) :
  UnrealEditor-Cmd EPS_Game.uproject -ExecutePythonScript=<script> -unattended -nosplash
Sortie : <repo>/Docs/J2_Renders/J3_Perso_PNJ.png
"""
import unreal
import os
import time

BEL = unreal.BlueprintEditorLibrary
proj_dir = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUT = os.path.normpath(os.path.join(proj_dir, "..", "..", "Docs", "J2_Renders", "J3_Perso_PNJ.png"))
unreal.log_warning("EPS_RENDERJ3 -> " + OUT)

unreal.EditorLevelLibrary.load_level("/Game/ThirdPerson/Lvl_ThirdPerson")
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

char_bp = unreal.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
npc_bp = unreal.EditorAssetLibrary.load_asset("/Game/Gameplay/BP_NPC_Base")
char_cls = BEL.generated_class(char_bp)
npc_cls = BEL.generated_class(npc_bp)
unreal.log_warning("EPS_RENDERJ3 classes char=" + str(char_cls is not None) + " npc=" + str(npc_cls is not None))

char = sub.spawn_actor_from_class(char_cls, unreal.Vector(-350, 0, 20), unreal.Rotator(pitch=0, yaw=90, roll=0))
npc = sub.spawn_actor_from_class(npc_cls, unreal.Vector(50, 0, 20), unreal.Rotator(pitch=0, yaw=-90, roll=0))
char.set_actor_label("J3_TEST_Perso")
npc.set_actor_label("J3_TEST_PNJ_Ami")
unreal.log_warning("EPS_RENDERJ3 spawned char=" + str(char is not None) + " npc=" + str(npc is not None))

cam = sub.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(-950, -950, 550), unreal.Rotator(pitch=-24, yaw=45, roll=0))
cam.get_editor_property("camera_component").set_editor_property("field_of_view", 60.0)

unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, OUT, cam, delay=1.0)
time.sleep(6)
unreal.log_warning("EPS_RENDERJ3 DONE exists=" + str(os.path.exists(OUT)))
