"""Rend les vues de présentation de la moto Zenvora.

Usage : blender -b Zenvora.blend --python rendu_zenvora.py
"""
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'Rendus'
OUT.mkdir(exist_ok=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'
S.cycles.samples = 24
S.cycles.use_denoising = True
S.cycles.device = 'CPU'
S.render.resolution_percentage = 100
S.render.image_settings.file_format = 'PNG'
S.render.image_settings.color_mode = 'RGB'

shots = [
    ('Cam_Hero_34', 'Zenvora_Rendu_Hero_34.png'),
    ('Cam_Profil_Droit', 'Zenvora_Rendu_Profil_Droit.png'),
    ('Cam_Arriere_34', 'Zenvora_Rendu_Arriere_34.png'),
    ('Cam_Detail_Avant', 'Zenvora_Rendu_Detail_Avant.png'),
]
for cam_name, filename in shots:
    cam = bpy.data.objects.get(cam_name)
    if cam is None:
        print('CAMERA_MISSING', cam_name)
        continue
    S.camera = cam
    S.render.resolution_x = 1600
    S.render.resolution_y = 1000
    S.render.filepath = str(OUT / filename)
    bpy.ops.render.render(write_still=True)
    print('RENDERED', filename, flush=True)
print('RENDUS_ZENVORA_TERMINES')
