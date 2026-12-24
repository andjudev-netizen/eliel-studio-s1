"""Babi Life - Lycee Moderne : textures PBR procedurales / derivees de photos CC0.
Genere les images dans Textures/. A executer avec le Python systeme (numpy + Pillow).
"""
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw
import numpy as np, math, random
T = Path(__file__).resolve().parent / 'Textures'
T.mkdir(exist_ok=True)
rng = np.random.default_rng(24122026)

def tile_noise(n, beta=1.8, seed=1):
    r = np.random.default_rng(seed).random((n, n))
    F = np.fft.fft2(r)
    fy = np.fft.fftfreq(n)[:, None] * n
    fx = np.fft.fftfreq(n)[None, :] * n
    k = np.sqrt(fx * fx + fy * fy)
    k[0, 0] = 1.0
    F /= k ** beta
    F[0, 0] = 0
    x = np.fft.ifft2(F).real
    return (x - x.min()) / (x.max() - x.min())

def normals_from_height(h, strength=2.0):
    gx = np.gradient(h, axis=1) * strength
    gy = np.gradient(h, axis=0) * strength
    nx, ny, nz = -gx, gy, np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / l, ny / l, nz / l
    return np.uint8(np.clip(np.dstack([(nx * .5 + .5), (-ny * .5 + .5), (nz * .5 + .5)]) * 255, 0, 255))

def save_rgb(arr, name):
    Image.fromarray(np.uint8(np.clip(arr, 0, 255))).save(T / name, quality=93)

def lum_src(name):
    a = np.asarray(Image.open(T / name).convert('RGB'), dtype=np.float32) / 255.0
    l = a.mean(axis=2)
    l = (l - l.mean()) / (l.std() + 1e-6)
    return np.clip(0.84 + l * 0.16, 0.52, 1.18)

def plaster(name, target, seed, streak=0.0):
    n = 1024
    l = lum_src('plastered_wall_02_diff_1k.jpg')
    coarse = tile_noise(n, 2.4, seed)
    fine = tile_noise(n, 1.1, seed + 11)
    rgb = np.zeros((n, n, 3), np.float32)
    t = np.array(target, np.float32) / 255.0
    mul = l * (0.82 + 0.27 * coarse) * (0.92 + 0.14 * fine)
    rgb[:] = t[None, None, :] * mul[:, :, None]
    # Taches et coulures (plus sombres / plâtre lessivé)
    dirt = np.clip((tile_noise(n, 2.0, seed + 37) - .55) * 2.5, 0, 1)
    rgb *= (1 - .26 * dirt[:, :, None])
    if streak > 0:
        # longues coulures verticales periodiques
        col = tile_noise(n, 1.4, seed + 4).mean(axis=0)
        col = (col - col.mean())
        col = np.where(col > 0.03, np.clip(col * 4, 0, 1), 0)
        col = np.array(Image.fromarray(np.uint8(col[:, None] * 255)).resize((n, n)).filter(ImageFilter.GaussianBlur(2)), np.float32).mean(axis=1) / 255.0
        r = np.tile(col, (n, 1))
        r = np.roll(r, (seed * 37) % n, axis=1)
        rgb *= (1 - streak * r[:, :, None])
    save_rgb(rgb * 255, name)

# Plâtres colorés : rouge oxyde, crème chaulée, ocre, gris ciment, bleu-vert délavé
plaster(' rouge_platre_diff.jpg'.strip(), (175, 66, 62), 3, .10)
plaster('creme_platre_diff.jpg', (226, 211, 176), 7, .22)
plaster('ocre_platre_diff.jpg', (205, 164, 96), 13, .26)
plaster('vert_delave_diff.jpg', (107, 151, 144), 19, .25)
plaster('gris_ciment_diff.jpg', (136, 131, 119), 23, .22)

# Latérite poussiéreuse : sol rouge-brun, cailloux, petits nids-de-poule
N = 1024
big = tile_noise(N, 1.7, 101)
mid = tile_noise(N, .85, 102)
fine = tile_noise(N, .15, 103)
h = .48 * big + .30 * mid + .22 * fine
c0 = np.array([113, 74, 55], np.float32); c1 = np.array([196, 135, 92], np.float32)
mix = np.clip((h - .22) / .55, 0, 1)[:, :, None]
lat = c0 + (c1 - c0) * mix
# cailloux et graviers
pil = Image.fromarray(np.uint8(np.clip(lat, 0, 255)))
d = ImageDraw.Draw(pil)
for i in range(1900):
    x, y = int(rng.integers(0, N)), int(rng.integers(0, N))
    r = int(rng.choice([1, 1, 1, 2, 2, 3, 4]))
    col = tuple(int(c) for c in np.clip(np.array(rng.choice([[208, 190, 162], [76, 66, 58], [226, 206, 172], [130, 99, 76]])) + rng.integers(-12, 12), 0, 255))
    d.ellipse([x-r, y-r, x+r, y+r], fill=col)
lat = np.asarray(pil, np.float32)
# taches d'humidité et d'huile
st = tile_noise(N, 2.2, 177)
lat *= (1 - .28 * np.clip((st - .55) * 2.2, 0, 1)[:, :, None])
save_rgb(lat, 'laterite_diff.jpg')
save_rgb(normals_from_height(h * 8 + fine * 4, 3.2), 'laterite_nor.jpg')

# Parpaings de ciment (1.6 m x 1.6 m par tuile)
S = 1024
blk = np.ones((S, S), np.float32)
mortar = np.zeros((S, S), np.float32)
for row in range(8):
    y0, y1 = row * 128, (row + 1) * 128
    off = 128 if row % 2 else 0
    for col in range(-1, 5):
        x0, x1 = off + col * 256, off + (col + 1) * 256
        mortar[y0:y0+7, max(0,x0):min(S,x1)] = 1
        mortar[y0:y1, max(0,x0):max(0,x0+6)] = 1
        if 0 <= x0 < S: mortar[y0:y1, x0:x0+7] = 1
        if 0 <= x1 < S: mortar[y0:y1, x1-6:x1] = 1
blk = 1 - mortar
vari = tile_noise(S, 1.7, 211)
gg = tile_noise(S, .15, 212)
shade = 0.82 + .3 * vari + .08 * (gg - .5)
rgb = np.stack([(128 + 18 * vari) * shade, (121 + 13 * vari) * shade, (108 + 10 * vari) * shade], axis=2)
rgb *= (.58 + .42 * blk)[:, :, None]  # joints plus sombres
# taches de salpêtre et d'humidité
moss = np.clip((tile_noise(S, 1.15, 213) - .55) * 3.0, 0, 1)
rgb = rgb * (1 - .22 * moss[:, :, None]) + np.array([76, 84, 55]) * (.22 * moss[:, :, None])
save_rgb(rgb, 'parpaing_base_diff.jpg')
hpa = blk.astype(np.float32) * .55 + vari * .18 + gg * .05
save_rgb(normals_from_height(hpa, 4.4), 'parpaing_nor.jpg')
# Variantes teintées (gardent les joints et les taches)
base = rgb / 255.0
gm = base.mean(axis=2, keepdims=True)
for nm, col in [('parpaing_ocre_diff.jpg', (0.83, 0.62, 0.33)), ('parpaing_bleu_diff.jpg', (0.37, 0.54, 0.58)), ('parpaing_rose_diff.jpg', (0.72, 0.48, 0.43)), ('parpaing_vert_diff.jpg', (0.42, 0.57, 0.45))]:
    out = gm * 2.55 * np.array(col)[None, None, :] * (.92 + .10 * tile_noise(S, 1.7, 220)[:, :, None])
    save_rgb(out * 255, nm)

# Tôles ondulées rouillées (tuile 1.6 m ; 16 ondulations)
u = np.linspace(0, 1, S, endpoint=False)[None, :]
v = np.linspace(0, 1, S, endpoint=False)[:, None]
wave = .5 + .5 * np.sin(2 * np.pi * 16 * u + 0.4)
rustn = tile_noise(S, 1.25, 301)
rustm = np.clip((rustn - .48) * 2.6, 0, 1)
zn = tile_noise(S, .2, 302)
zinc = np.array([115, 122, 120], np.float32)
rust = np.array([144, 77, 42], np.float32)
dark = np.array([88, 52, 35], np.float32)
t = (zinc[None, None, :] + (rust - zinc)[None, None, :] * rustm[:, :, None])
t = t * (.55 + .45 * wave[:, :, None]) * (.86 + .24 * zn[:, :, None])
t = t * (1 - .23 * np.clip(rustm - .4, 0, 1)[:, :, None])
save_rgb(t, 'tole_rouille_diff.jpg')
save_rgb(normals_from_height(wave * 3.0 + rustn * 1.0 + zn * .25, 4.8), 'tole_rouille_nor.jpg')
# tole plus grise, plus saine
zinc2 = np.array([138, 143, 139], np.float32)
t2 = zinc2[None, None, :] * (.60 + .40 * wave[:, :, None]) * (.86 + .22 * zn[:, :, None])
rm2 = np.clip((rustn - .65) * 4, 0, 1)
t2 = t2 * (1 - .65 * rm2[:, :, None]) + rust[None, None, :] * (.65 * rm2[:, :, None])
save_rgb(t2, 'tole_grise_diff.jpg')

# Peinture verte écaillée sur les portails en fer
vg0 = np.array([34, 63, 54], np.float32); vg1 = np.array([53, 88, 76], np.float32)
vg = vg0[None, None, :] + (vg1 - vg0)[None, None, :] * (wave[:, :, None] * .65 + .35 * zn[:, :, None])
peel = np.clip((tile_noise(S, 1.45, 422) - .56) * 4.3, 0, 1)
vg = vg * (1 - .68 * peel[:, :, None]) + np.array([133, 84, 51], np.float32)[None, None, :] * (.68 * peel[:, :, None])
vg *= (.82 + .25 * tile_noise(S, 1.9, 423)[:, :, None])
save_rgb(vg, 'vert_fer_diff.jpg')

# Poussière claire (variante de la latérite, pour les zones tassées)
lat2 = c0 + (c1 - c0) * np.clip((h + .25) / .8, 0, 1)[:, :, None]
lat2 = lat2 * np.array([1.08, 1.03, .98], np.float32)
lat2 = lat2 * (1 - .18 * np.clip((st - .55) * 2.2, 0, 1)[:, :, None])
save_rgb(lat2, 'laterite_claire_diff.jpg')

# Bois de porte / planches : dérivé de l'écorce photographiée
b = np.asarray(Image.open(T / 'bark_brown_02_diff_1k.jpg').convert('RGB'), np.float32) / 255.0
b = b * np.array([0.38, 0.31, 0.24], np.float32)
b = b * (0.82 + 0.32 * tile_noise(1024, 1.0, 399)[:, :, None])
save_rgb(b * 255, 'bois_planches_diff.jpg')

# Vitre sale (la couleur réfléchit le ciel dans Blender/Unreal)
Image.new('RGB', (64, 64), (28, 50, 55)).save(T / 'vitre_sombre.jpg', quality=92)
print('TEXTURES_OK', len(list(T.glob('*.jpg'))))
