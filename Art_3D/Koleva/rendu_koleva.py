"""Rend les deux vues de présentation de Koleva V7 depuis le .blend.

Usage : blender -b Koleva_V7.blend --python rendu_koleva.py
"""
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'Rendus'
OUT.mkdir(exist_ok=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'
S.cycles.samples = 40
S.cycles.use_denoising = True
S.cycles.device = 'CPU'
S.render.resolution_percentage = 100
S.render.image_settings.file_format = 'PNG'

shots = [
    ('Cam_Hero_Relief', 'Rendu_Koleva_V7_Relief.png', 1920, 1280),
    ('Cam_Plan_V7', 'Rendu_Koleva_V7_Plan.png', 1920, 1280),
]
for cam_name, filename, w, h in shots:
    cam = bpy.data.objects.get(cam_name)
    if cam is None:
        print('CAMERA_MISSING', cam_name)
        continue
    S.camera = cam
    S.render.resolution_x = w
    S.render.resolution_y = h
    S.render.filepath = str(OUT / filename)
    bpy.ops.render.render(write_still=True)
    print('RENDERED', filename, flush=True)
print('RENDUS_KOLEVA_TERMINES')
