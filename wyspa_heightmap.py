"""
WYSPA / KANIBALE — Skrypt #1: generator heightmapy gwiazdy
===========================================================
Wysyłany do Blendera przez TCP bridge. Wykonuje się w kontekście sceny.

Generuje:
  - teren wyspy 2000x2000 studs w topologii gwiazdy
  - 4 promienie (obozowiska) + plaża u podstawy pionowego promienia
  - rdzeń Mchu w środku (lekko wklęsły -> tunele)
  - brzeg opadający do wody
  - EMPTY z tagami jako kontrakt dla CC (dokument #4, sekcja 6)

Eksport: heightmapa PNG 16-bit (import terenu Roblox) + FBX z tagami.

STUD = 1 jednostka Blendera. Skala 1:1, zero konwersji, zero pomyłek.
"""

import bpy
import bmesh
import math
import random
from mathutils import Vector

# ============================================================
# PARAMETRY — wszystko do tuningu tutaj
# ============================================================

SEED = 20260715

# Rozmiar (dokument #4, sekcja 3 — po ustaleniach: 2000x2000)
ISLAND_SIZE = 2000.0          # studs, bok kwadratu
GRID_RES = 256                # rozdzielczość siatki (256 = ~7.8 studs/quad)

# Wysokości
SEA_LEVEL = 0.0
BEACH_HEIGHT = 3.0
JUNGLE_BASE = 45.0            # bazowy poziom dżungli
RIDGE_HEIGHT = 120.0          # grzbiety wzdłuż promieni (pionowość!)
CORE_DEPTH = -30.0            # rdzeń Mchu — czyta się jako "niżej"
CORE_NOISE_DAMP = 0.7         # tłumienie szumu w niecce (0..1) — sucha rogatka
CAMP_FLATTEN = 40.0           # wysokość płaskowyżu obozowiska (5 pod dżunglą)

# Topologia gwiazdy
RAY_COUNT = 4
RAY_LENGTH = 700.0            # plaża -> obozowisko, studs
RAY_WIDTH = 220.0             # szerokość promienia
CORE_RADIUS = 175.0           # rdzeń Mchu (350 średnicy)
TUNNEL_RING_RADIUS = 140.0    # obwód wejść do tuneli — KONTRAKT, niezależny od CORE_RADIUS
BEACH_RADIUS = 160.0
BEACH_FLATTEN_FALLOFF = 150.0 # dystans podjazdu plaża->dżungla (łagodność stoku)
CAMP_RADIUS = 90.0            # płaski teren obozowiska
EXPEDITION_CLEARING = 55.0    # polana wraku — mniejsza, nie skaża dżungli
SHORE_FALLOFF = 180.0         # jak szybko opada do wody

# Kąty promieni (stopnie, 0 = na wschód, CCW).
# Wg szkicu: plaża na dole (pion w dół), 4 obozowiska rozstrzelone.
RAY_ANGLES = [135.0, 55.0, 200.0, 340.0]
RAY_FAMILIES = ["Sol", "Popiol", "Ochra", "Expedition"]  # 4. promień = wrak II ekspedycji
BEACH_ANGLE = 270.0           # plaża = "początek gry", u podstawy pionu

# Szum
NOISE_SCALE_LARGE = 0.0035
NOISE_SCALE_MID = 0.012
NOISE_SCALE_FINE = 0.045
NOISE_AMP_LARGE = 40.0
NOISE_AMP_MID = 14.0
NOISE_AMP_FINE = 4.0

# Grzbiety — modulacja szumem (żeby nie były torem bobslejowym)
RIDGE_NOISE_SCALE = 0.008     # częstotliwość wahań wzdłuż grzbietu (~125 studs fala)
RIDGE_NOISE_AMP = 0.6         # 0..1, ile grzbiet może stracić na wysokości w dołkach
RIDGE_GAP_THRESHOLD = 0.35    # poniżej tego progu szumu grzbiet znika (przerwa/przełęcz)

EXPORT_DIR = "D:/RobloxProjects/io/bridge/wyspa_export/"


# ============================================================
# SZUM (własny, bez zależności — value noise + fBm)
# ============================================================

_perm = list(range(256))
random.Random(SEED).shuffle(_perm)
_perm = _perm * 2


def _fade(t):
    return t * t * t * (t * (t * 6 - 15) + 10)


def _grad(h, x, y):
    h &= 3
    if h == 0:
        return x + y
    if h == 1:
        return -x + y
    if h == 2:
        return x - y
    return -x - y


def perlin2(x, y):
    xi = int(math.floor(x)) & 255
    yi = int(math.floor(y)) & 255
    xf = x - math.floor(x)
    yf = y - math.floor(y)
    u = _fade(xf)
    v = _fade(yf)
    aa = _perm[_perm[xi] + yi]
    ab = _perm[_perm[xi] + yi + 1]
    ba = _perm[_perm[xi + 1] + yi]
    bb = _perm[_perm[xi + 1] + yi + 1]
    x1 = _lerp(_grad(aa, xf, yf), _grad(ba, xf - 1, yf), u)
    x2 = _lerp(_grad(ab, xf, yf - 1), _grad(bb, xf - 1, yf - 1), u)
    return _lerp(x1, x2, v)


def _lerp(a, b, t):
    return a + t * (b - a)


def fbm(x, y, octaves=4, lacunarity=2.0, gain=0.5):
    amp = 1.0
    freq = 1.0
    total = 0.0
    norm = 0.0
    for _ in range(octaves):
        total += perlin2(x * freq, y * freq) * amp
        norm += amp
        amp *= gain
        freq *= lacunarity
    return total / norm if norm else 0.0


# ============================================================
# GEOMETRIA GWIAZDY
# ============================================================

def _smoothstep(edge0, edge1, x):
    if edge1 == edge0:
        return 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3 - 2 * t)


def ray_endpoint(angle_deg, length):
    a = math.radians(angle_deg)
    return Vector((math.cos(a) * length, math.sin(a) * length, 0.0))


def dist_to_segment(p, a, b):
    """Odległość punktu 2D od odcinka a-b."""
    ab = b - a
    ap = p - a
    denom = ab.length_squared
    if denom < 1e-9:
        return ap.length
    t = max(0.0, min(1.0, ap.dot(ab) / denom))
    proj = a + ab * t
    return (p - proj).length


def star_mask(x, y):
    """
    Zwraca 0..1 — ile 'lądu' jest w tym punkcie.
    1.0 = pełny ląd (promień/rdzeń), 0.0 = woda.
    """
    p = Vector((x, y))
    origin = Vector((0.0, 0.0))

    # rdzeń
    core_d = p.length
    m = 1.0 - _smoothstep(CORE_RADIUS, CORE_RADIUS + SHORE_FALLOFF, core_d)

    # promienie
    for ang in RAY_ANGLES:
        end = ray_endpoint(ang, RAY_LENGTH)
        d = dist_to_segment(p, origin, Vector((end.x, end.y)))
        ray_m = 1.0 - _smoothstep(RAY_WIDTH * 0.5, RAY_WIDTH * 0.5 + SHORE_FALLOFF, d)
        m = max(m, ray_m)

    # plaża (promień w dół, krótszy i szerszy)
    bend = ray_endpoint(BEACH_ANGLE, RAY_LENGTH * 0.55)
    d_beach = dist_to_segment(p, origin, Vector((bend.x, bend.y)))
    beach_m = 1.0 - _smoothstep(BEACH_RADIUS, BEACH_RADIUS + SHORE_FALLOFF, d_beach)
    m = max(m, beach_m)

    return max(0.0, min(1.0, m))


def ridge_influence(x, y):
    """Grzbiety wzdłuż osi promieni — pionowość bez kosztu w propach."""
    p = Vector((x, y))
    origin = Vector((0.0, 0.0))
    best = 0.0
    for ang in RAY_ANGLES:
        end = ray_endpoint(ang, RAY_LENGTH * 1.05)
        d = dist_to_segment(p, origin, Vector((end.x, end.y)))
        # grzbiet po BOKACH promienia, dolina w osi (ścieżka!)
        edge = abs(d - RAY_WIDTH * 0.42)
        infl = 1.0 - _smoothstep(0.0, RAY_WIDTH * 0.30, edge)
        best = max(best, infl)
    if best <= 0.0:
        return 0.0
    # modulacja szumem — offset odsprzęga od głównego szumu terenu
    n01 = 0.5 + 0.5 * fbm(x * RIDGE_NOISE_SCALE + 137.0,
                          y * RIDGE_NOISE_SCALE - 91.0, 3)
    # przerwy w grzbiecie: poniżej progu szum zamyka wał (miękko, bez klifu)
    gate = _smoothstep(RIDGE_GAP_THRESHOLD, RIDGE_GAP_THRESHOLD + 0.12, n01)
    # wahanie wysokości wzdłuż promienia
    varfac = 1.0 - RIDGE_NOISE_AMP * (1.0 - n01)
    return best * varfac * gate


def camp_flatten(x, y):
    """Płaskowyże obozowisk + plaża. Zwraca (waga, docelowa_wysokosc)."""
    p = Vector((x, y))
    best_w = 0.0
    best_h = 0.0
    for ang in RAY_ANGLES:
        c = ray_endpoint(ang, RAY_LENGTH)
        d = (p - Vector((c.x, c.y))).length
        w = 1.0 - _smoothstep(CAMP_RADIUS * 0.6, CAMP_RADIUS, d)
        if w > best_w:
            best_w = w
            best_h = CAMP_FLATTEN

    bc = ray_endpoint(BEACH_ANGLE, RAY_LENGTH * 0.55)
    d = (p - Vector((bc.x, bc.y))).length
    w = 1.0 - _smoothstep(BEACH_RADIUS * 0.5,
                          BEACH_RADIUS * 0.5 + BEACH_FLATTEN_FALLOFF, d)
    if w > best_w:
        best_w = w
        best_h = BEACH_HEIGHT

    return best_w, best_h


def height_at(x, y):
    mask = star_mask(x, y)
    if mask <= 0.001:
        return SEA_LEVEL - 8.0

    n = (fbm(x * NOISE_SCALE_LARGE, y * NOISE_SCALE_LARGE, 4) * NOISE_AMP_LARGE
         + fbm(x * NOISE_SCALE_MID, y * NOISE_SCALE_MID, 3) * NOISE_AMP_MID
         + fbm(x * NOISE_SCALE_FINE, y * NOISE_SCALE_FINE, 2) * NOISE_AMP_FINE)

    # rdzeń Mchu — wklęsły; szum wytłumiony w niecce (sucha rogatka tranzytowa)
    core_d = math.hypot(x, y)
    core_w = 1.0 - _smoothstep(0.0, CORE_RADIUS, core_d)
    n *= (1.0 - core_w * CORE_NOISE_DAMP)

    h = JUNGLE_BASE + n
    h += ridge_influence(x, y) * RIDGE_HEIGHT
    h += core_w * CORE_DEPTH

    # płaskowyże
    cw, ch = camp_flatten(x, y)
    if cw > 0.0:
        h = _lerp(h, ch, cw)

    # brzeg
    h = _lerp(SEA_LEVEL - 8.0, h, mask)
    return h


# ============================================================
# BUDOWA MESHA
# ============================================================

def build_terrain():
    name = "Wyspa_Terrain"
    if name in bpy.data.objects:
        obj = bpy.data.objects[name]
        bpy.data.objects.remove(obj, do_unlink=True)

    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    step = ISLAND_SIZE / GRID_RES
    half = ISLAND_SIZE * 0.5
    verts = []

    for j in range(GRID_RES + 1):
        row = []
        for i in range(GRID_RES + 1):
            x = -half + i * step
            y = -half + j * step
            z = height_at(x, y)
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)

    bm.verts.ensure_lookup_table()
    for j in range(GRID_RES):
        for i in range(GRID_RES):
            bm.faces.new((verts[j][i], verts[j][i + 1],
                          verts[j + 1][i + 1], verts[j + 1][i]))

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj["rbx_tag"] = "Terrain"
    return obj


# ============================================================
# TAGI — kontrakt z CC (dokument #4, sekcja 6)
# ============================================================

def place_marker(name, loc, tag):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'
    e.empty_display_size = 20.0
    e.location = loc
    e["rbx_tag"] = tag
    bpy.context.collection.objects.link(e)
    return e


def place_markers():
    made = []

    # rdzeń Mchu
    made.append(place_marker("Core_Mech_01", (0, 0, height_at(0, 0)), "Core_Mech"))

    # obozowiska rodzin + wrak II ekspedycji
    for idx, ang in enumerate(RAY_ANGLES):
        fam = RAY_FAMILIES[idx]
        c = ray_endpoint(ang, RAY_LENGTH)
        z = height_at(c.x, c.y)

        if fam == "Expedition":
            # Promień #4 — obóz poprzedniego badacza. Zero kanibali,
            # zero AI. Miejsce, gdzie gracz ROZUMIE, a nie gdzie gra rośnie.
            made.append(place_marker("Zone_Expedition_04",
                                     (c.x, c.y, z), "Zone_Expedition"))
            made.append(place_marker("Expedition_Camp_01",
                                     (c.x, c.y, z), "Expedition_Camp"))
            made.append(place_marker("Expedition_Journal_01",
                                     (c.x * 0.97, c.y * 0.97,
                                      height_at(c.x * 0.97, c.y * 0.97)),
                                     "Expedition_Journal"))
            made.append(place_marker("Expedition_Camera_01",
                                     (c.x * 1.02, c.y * 0.99,
                                      height_at(c.x * 1.02, c.y * 0.99)),
                                     "Expedition_Camera"))
            made.append(place_marker("Expedition_Remains_01",
                                     (c.x * 1.04, c.y * 1.03,
                                      height_at(c.x * 1.04, c.y * 1.03)),
                                     "Expedition_Remains"))
            continue

        made.append(place_marker(f"Zone_{fam}_{idx+1:02d}",
                                 (c.x, c.y, z), f"Zone_{fam}"))
        made.append(place_marker(f"Lair_Entrance_{fam}_{idx+1:02d}",
                                 (c.x * 0.88, c.y * 0.88,
                                  height_at(c.x * 0.88, c.y * 0.88)),
                                 "Lair_Entrance"))
        made.append(place_marker(f"PigmentPit_{fam}_{idx+1:02d}",
                                 (c.x * 0.95, c.y * 0.95,
                                  height_at(c.x * 0.95, c.y * 0.95)),
                                 "PigmentPit"))

    # plaża + wrak
    b = ray_endpoint(BEACH_ANGLE, RAY_LENGTH * 0.55)
    bz = height_at(b.x, b.y)
    made.append(place_marker("CampFire_01", (b.x, b.y, bz), "CampFire"))
    made.append(place_marker("Extraction_01", (b.x + 25, b.y + 15,
                                               height_at(b.x + 25, b.y + 15)),
                             "Extraction"))

    # wejścia do tuneli — na obwodzie rdzenia
    for k in range(6):
        a = math.radians(k * 60.0)
        tx = math.cos(a) * TUNNEL_RING_RADIUS
        ty = math.sin(a) * TUNNEL_RING_RADIUS
        made.append(place_marker(f"TunnelMouth_{k+1:02d}",
                                 (tx, ty, height_at(tx, ty)), "TunnelMouth"))
    return made


# ============================================================
# EKSPORT HEIGHTMAPY (16-bit PNG pod import terenu Roblox)
# ============================================================

def export_heightmap(res=1024):
    img_name = "Wyspa_Heightmap"
    if img_name in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[img_name])
    img = bpy.data.images.new(img_name, width=res, height=res,
                              float_buffer=True, is_data=True)

    half = ISLAND_SIZE * 0.5
    hmin, hmax = 1e9, -1e9
    grid = []
    for j in range(res):
        row = []
        for i in range(res):
            x = -half + (i / (res - 1)) * ISLAND_SIZE
            y = -half + (j / (res - 1)) * ISLAND_SIZE
            h = height_at(x, y)
            hmin = min(hmin, h)
            hmax = max(hmax, h)
            row.append(h)
        grid.append(row)

    span = (hmax - hmin) or 1.0
    px = []
    for j in range(res):
        for i in range(res):
            v = (grid[j][i] - hmin) / span
            px.extend([v, v, v, 1.0])

    img.pixels = px
    img.filepath_raw = EXPORT_DIR + "wyspa_heightmap.png"
    img.file_format = 'PNG'
    img.save()
    return hmin, hmax, img.filepath_raw


# ============================================================
# RUN
# ============================================================

def main():
    print("=" * 60)
    print("WYSPA / KANIBALE — heightmapa gwiazdy")
    print("=" * 60)

    terrain = build_terrain()
    print(f"[+] Teren: {len(terrain.data.vertices)} vertów, "
          f"{ISLAND_SIZE:.0f}x{ISLAND_SIZE:.0f} studs")

    markers = place_markers()
    print(f"[+] Markery: {len(markers)} (kontrakt tagów dok. #4 sek. 6)")

    hmin, hmax, path = export_heightmap()
    print(f"[+] Heightmapa: {path}")
    print(f"[+] Zakres wysokości: {hmin:.1f} .. {hmax:.1f} studs")
    print(f"[i] Import w Studio: Terrain Editor -> Import -> "
          f"Size (2000, {hmax-hmin:.0f}, 2000)")
    print("=" * 60)


main()

