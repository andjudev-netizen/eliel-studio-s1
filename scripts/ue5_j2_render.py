"""J2 render (David): capture le niveau Third Person depuis UE 5.9.

Executer via UnrealEditor-Cmd (chemin du script SANS espaces dans l'argument
-ExecutePythonScript, sinon UE tronque le chemin ; copie temporaire OK) :
  UnrealEditor-Cmd EPS_Game.uproject -ExecutePythonScript=<script> -unattended -nosplash

- Charge /Game/ThirdPerson/Lvl_ThirdPerson
- Camera a (-1050,-1050,680), pitch -27, yaw 45, FOV 65
- take_high_res_screenshot 1280x720 -> <repo>/Docs/J2_Renders/Lvl_ThirdPerson_J2.png
- Ne sauvegarde JAMAIS le niveau (aucune modification persistee).
"""
import unreal
import os
import time

proj_dir = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
out = os.path.join(proj_dir, "..", "..", "Docs", "J2_Renders", "Lvl_ThirdPerson_J2.png")
out = os.path.normpath(out)
unreal.log_warning("EPS_RENDER start -> " + out)

try:
    unreal.EditorLevelLibrary.load_level("/Game/ThirdPerson/Lvl_ThirdPerson")
except Exception as e:
    unreal.log_warning("EPS_RENDER load_level WARN: " + str(e))

sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cam = sub.spawn_actor_from_class(
    unreal.CameraActor,
    unreal.Vector(-1050, -1050, 680),
    unreal.Rotator(pitch=-27, yaw=45, roll=0),
)
cam.get_editor_property("camera_component").set_editor_property("field_of_view", 65.0)

unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out, cam, delay=1.0)
time.sleep(6)  # la tache screenshot se termine pendant les frames suivantes / a la sortie
unreal.log_warning("EPS_RENDER DONE exists=" + str(os.path.exists(out)))
