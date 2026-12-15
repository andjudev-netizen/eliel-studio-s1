"""J3 render (David): personnage Third Person + PNJ spawn dans le niveau, capture UE5.9.

Version testee le 15/12/2026 (EXIT=0) : capture du monde EDITEUR
(force_game_view=False) - les acteurs spawnes dans le monde editeur y sont
visibles (mannequins), avec les gizmos d'editeur (sprites Camera/PlayerStart,
arcs SpringArm). Une capture PIE des memes acteurs n'a pas fonctionne en
UnrealEditor-Cmd (API PIE asynchrone 5.9 bloque sans tick) : pour le vrai
rendu jeu, ouvrir le projet dans l'editeur GUI et appuyer sur Play.
Transitoire : aucun acteur n'est sauvegarde dans le niveau.
Executer via UnrealEditor-Cmd (copie temporaire, chemin sans espaces) :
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
char_cls = BEL.generated_class(unreal.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"))
npc_cls = BEL.generated_class(unreal.EditorAssetLibrary.load_asset("/Game/Gameplay/BP_NPC_Base"))
char = sub.spawn_actor_from_class(char_cls, unreal.Vector(-650, -150, 95), unreal.Rotator(pitch=0, yaw=75, roll=0))
npc = sub.spawn_actor_from_class(npc_cls, unreal.Vector(-380, -60, 95), unreal.Rotator(pitch=0, yaw=-105, roll=0))
char.set_actor_label("J3_TEST_Perso")
npc.set_actor_label("J3_TEST_PNJ_Ami")
unreal.log_warning("EPS_RENDERJ3 spawned char=" + str(char is not None) + " npc=" + str(npc is not None))

cam = sub.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(-1250, -1250, 560), unreal.Rotator(pitch=-22, yaw=45, roll=0))
cam.get_editor_property("camera_component").set_editor_property("field_of_view", 60.0)

unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, OUT, cam, delay=1.0, force_game_view=False)
time.sleep(6)
unreal.log_warning("EPS_RENDERJ3 DONE exists=" + str(os.path.exists(OUT)))
