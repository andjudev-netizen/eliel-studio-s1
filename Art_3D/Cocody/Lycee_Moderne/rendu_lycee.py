"""Rend les apercus Cycles du Lycee Moderne depuis le .blend de production.
Usage : blender -b Lycee_Moderne_Quartier.blend --python rendu_lycee.py
"""
import bpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
S = bpy.context.scene
OUT = ROOT / 'Rendus'
OUT.mkdir(exist_ok=True)
S.render.engine = 'CYCLES'
S.cycles.samples = 48
S.cycles.use_denoising = True
S.cycles.device = 'CPU'
S.render.resolution_x = 1280
S.render.resolution_y = 768
S.render.resolution_percentage = 100
S.render.image_settings.file_format = 'PNG'

shots = [
    ('Camera_Portail', 'Rendu_Portail_Lycee_Moderne.png'),
    ('Camera_Quartier', 'Rendu_Quartier_Vue_Haute.png'),
    ('Camera_Rue_Maisons', 'Rendu_Rue_Maisons.png'),
    ('Camera_Cour', 'Rendu_Cour_Batiment.png'),
]
for cam_name, filename in shots:
    cam = bpy.data.objects.get(cam_name)
    if cam is None:
        print('CAMERA_MISSING', cam_name)
        continue
    S.camera = cam
    S.render.filepath = str(OUT / filename)
    bpy.ops.render.render(write_still=True)
    print('RENDERED', filename, flush=True)
print('RENDUS_TERMINES')
