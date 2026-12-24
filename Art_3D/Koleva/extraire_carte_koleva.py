"""Extrait la silhouette et les terrasses de relief de la carte Koleva V7.

Entrée  : References/Koleva_V7_reference.png (1536 x 1024, image fournie par l'utilisateur)
Sortie  : carte_koleva_contours.json (polygones de la côte et des terrasses, en pixels)
          carte_koleva_mesures.json (surfaces, périmètre, cadre)

La silhouette est le plus grand composant clair de l'image (seuil 30/255).
Les petits trous intérieurs (textes, étiquettes) sont comblés pour la géométrie ;
les vrais bassins restent peints dans la texture de la carte.
"""
from pathlib import Path
import json
import math
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
REF = ROOT / 'References' / 'Koleva_V7_reference.png'
PX_TO_M = 8.0                       # échelle de travail provisoire : 1 pixel = 8 m
THRESHOLD = 30                      # séparation terre / mer de l'image
# Distance à la côte (pixels) et altitude (m) des terrasses successives.
BANDS = [(0.0, 80.0), (16.0, 125.0), (36.0, 180.0), (60.0, 250.0),
         (90.0, 340.0), (125.0, 450.0), (165.0, 580.0), (205.0, 750.0)]
EPS = {0: 1.7, 1: 1.6, 2: 1.4, 3: 1.3, 4: 1.3, 5: 1.2, 6: 1.2, 7: 1.2}


def main():
    im = cv2.imread(str(REF))
    if im is None:
        raise SystemExit('Image absente : ' + str(REF))
    h, w = im.shape[:2]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    initial = (gray >= THRESHOLD).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(initial, 8)
    largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    coast_mask = (labels == largest).astype(np.uint8)

    # contour extérieur détaillé de la côte
    contours, _ = cv2.findContours(coast_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    coast = max(contours, key=cv2.contourArea)
    x, y, bw, bh = cv2.boundingRect(coast)
    filled = np.zeros_like(coast_mask)
    cv2.drawContours(filled, [coast], -1, 1, -1)
    d = cv2.distanceTransform(filled, cv2.DIST_L2, 5)
    d = cv2.GaussianBlur(d, (0, 0), 4.0)
    land_area_m2 = float(filled.sum()) * PX_TO_M * PX_TO_M
    coast_len_m = float(cv2.arcLength(coast, True)) * PX_TO_M

    levels = []
    for li, (thr, z_m) in enumerate(BANDS):
        if li == 0:
            mm = filled.copy()
        else:
            mm = ((d >= thr) & (filled > 0)).astype(np.uint8)
        cs, hierarchy = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cs = [c for c in cs if cv2.contourArea(c) >= 6.0]
        cs.sort(key=cv2.contourArea, reverse=True)
        polys = []
        for c in cs:
            ap = cv2.approxPolyDP(c, EPS.get(li, 1.5), True).reshape(-1, 2)
            pts = [[int(px), int(py)] for px, py in ap]
            if len(pts) >= 3:
                polys.append(pts)
        levels.append({
            'level': li, 'threshold_px': thr, 'z_m': z_m,
            'area_m2': float(mm.sum()) * PX_TO_M * PX_TO_M,
            'polygons': polys,
        })
        print('NIVEAU', li, 'seuil', thr, 'z', z_m, 'polygones', len(polys),
              'points', sum(len(p) for p in polys),
              'surface km2', round(mm.sum() * PX_TO_M * PX_TO_M / 1e6, 2))

    # quelques repères (coordonnées pixels dans l'image de référence)
    landmarks = {
        'pixels_carte': [w, h], 'cadre_px': [int(x), int(y), int(bw), int(bh)],
        'echelle_m_par_pixel': PX_TO_M,
        'emprise_m': [bw * PX_TO_M, bh * PX_TO_M],
        'surface_terres_km2': land_area_m2 / 1e6,
        'longueur_cote_km': coast_len_m / 1000.0,
        'hauteur_max_m': BANDS[-1][1],
    }
    data = {'width': w, 'height': h, 'px_to_m': PX_TO_M,
            'emprise_px': [int(x), int(y), int(bw), int(bh)],
            'levels': levels, 'landmarks': landmarks}
    (ROOT / 'carte_koleva_contours.json').write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    (ROOT / 'carte_koleva_mesures.json').write_text(json.dumps(landmarks, ensure_ascii=False, indent=2), encoding='utf-8')

    # masque de contrôle (silhouette pleine) — léger, pour reproductibilité
    cv2.imwrite(str(ROOT / 'References' / 'Koleva_V7_masque.png'), filled * 255)
    print('TERRAINS', round(land_area_m2 / 1e6, 2), 'km2', 'COTE', round(coast_len_m / 1000, 1), 'km')
    print('BOITE', x, y, bw, bh, 'EMPRISE_M', bw * PX_TO_M, bh * PX_TO_M)


if __name__ == '__main__':
    main()
