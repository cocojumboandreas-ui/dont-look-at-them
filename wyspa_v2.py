"""
WYSPA / KANIBALE — Generator v2
================================
ZMIANA KIERUNKU vs v1:
  v1 traktował gwiazdę jako KSZTAŁT LĄDU -> wyszła rozgwiazda w wodzie.
  v2: wyspa to PEŁNA BRYŁA z nieregularnym brzegiem (zatoczki, półwyspy,
      plaże dookoła). Gwiazda żyje w MAPIE GĘSTOŚCI — jako przecinki
      i polany w gęstej dżungli, nie jako kontur.

Wypluwa DWIE mapy:
  1. wyspa_heightmap.png  -> teren (Terrain Editor -> Import)
  2. wyspa_density.png    -> gęstość dżungli (biały = gęsto, czarny = polana)
                             czyta ją generator kitu dżungli

Teren jest PŁASKI i CHODLIWY. Zasłanianie horyzontu robi baldachim,
nie teren. Skalisty rdzeń w środku to landmark + dom Mchu (tunele w skale).

STUD = 1 jednostka Blendera. Skala 1:1.
"""

import bpy
import bmesh
import math
import random
from mathutils import Vector

# ============================================================
# PARAMETRY
# ============================================================

SEED = 20260715

# --- rozmiar ---
# UWAGA (2026-07-30): ŻYWA mapa w Studio = wynik TEGO generatora ROZCIĄGNIĘTY
# ×1.75 w Luau (heightmap/density assets bez zmian, mapowanie u=(x+3500)/7000).
# Wyspa jest teraz 7000×7000, wysokości BEZ zmian (dalej chodliwa), markery ×1.75.
# NIE regenerowano przez Blender (most był down). Świeży run tego pliku z
# ISLAND_SIZE=7000 dałby INNĄ wyspę (inny szum) — użyj tylko jeśli świadomie
# chcesz nową mapę i przeskaluj też COAST_RADIUS/dystanse ×1.75 + noise ÷1.75.
ISLAND_SIZE = 4000.0          # bok kwadratu, studs. (żywa mapa: 4000 ×1.75 = 7000)
GRID_RES = 384                # siatka podglądowa w Blenderze
HEIGHTMAP_RES = 1024          # PNG do importu w Studio
DENSITY_RES = 512             # PNG gęstości dżungli

# --- brzeg: nieregularna bryła, nie rozgwiazda ---
COAST_RADIUS = 1500.0         # bazowy promień wyspy
COAST_LOBE_SCALE = 0.9        # duże płaty/półwyspy (niska częstotliwość)
COAST_LOBE_AMP = 0.52         # duże płaty — zmienność ~30% promienia
COAST_COVE_SCALE = 2.4        # zatoczki (wyższa częstotliwość)
COAST_COVE_AMP = 0.26
SHORE_FALLOFF = 120.0         # miękkość linii brzegowej

# --- wysokości: PŁASKO ---
SEA_LEVEL = 0.0
BEACH_HEIGHT = 4.0
BEACH_WIDTH = 110.0           # szerokość piaszczystego pasa
JUNGLE_BASE = 38.0            # płaskowyż dżungli
RELIEF_AMP = 13.0             # delikatne pofalowanie (NIE wały)
RELIEF_SCALE = 0.0022

# --- skalisty rdzeń (landmark + dom Mchu) ---
CORE_RADIUS = 320.0
CORE_ROCK_HEIGHT = 42.0       # łagodne wypiętrzenie, ~8 stopni
CORE_ROUGH_AMP = 9.0          # poszarpanie skały
CORE_ROUGH_SCALE = 0.02
TUNNEL_RING_RADIUS = 260.0    # KONTRAKT — niezależny od CORE_RADIUS

# --- obozowiska (gwiazda = TRASY, nie kontur) ---
RAY_ANGLES = [135.0, 55.0, 200.0, 340.0]
RAY_FAMILIES = ["Sol", "Popiol", "Ochra", "Expedition"]
CAMP_DIST_FRAC = 0.72         # jak daleko od środka, jako % promienia brzegu
CAMP_RADIUS = 130.0           # polana obozowiska
CAMP_FLATTEN_FALLOFF = 170.0  # łagodne wtopienie w teren

BEACH_ANGLE = 270.0           # plaża startowa — południe
BEACH_CAMP_DIST_FRAC = 0.93   # przy samym brzegu
BEACH_CAMP_RADIUS = 150.0

# --- MAPA GĘSTOŚCI: tu żyje gwiazda ---
PATH_WIDTH = 55.0             # przecinka przez dżunglę
PATH_SOFT = 90.0              # miękkie krawędzie przecinki
DENSITY_BASE = 1.0            # dżungla domyślnie: gęsta jak cholera
DENSITY_PATH = 0.12           # na ścieżce prawie nic
DENSITY_CAMP = 0.05           # polana obozowiska
DENSITY_BEACH = 0.10          # piach
DENSITY_ROCK = 0.25           # skalisty rdzeń — rzadziej, ale korzenie zostają
DENSITY_NOISE_SCALE = 0.004   # naturalne przerzedzenia i gęstwiny
DENSITY_NOISE_AMP = 0.30

EXPORT_DIR = "D:/RobloxProjects/io/bridge/wyspa_export/"


# ============================================================
# SZUM
# ============================================================

_perm = list(range(256))
random.Random(SEED).shuffle(_perm)
_perm = _perm * 2


def _fade(t):
    return t * t * t * (t * (t * 6 - 15) + 10)


def _lerp(a, b, t):
    return a + t * (b - a)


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


def fbm(x, y, octaves=4, lacunarity=2.0, gain=0.5):
    amp, freq, total, norm = 1.0, 1.0, 0.0, 0.0
    for _ in range(octaves):
        total += perlin2(x * freq, y * freq) * amp
        norm += amp
        amp *= gain
        freq *= lacunarity
    return total / norm if norm else 0.0


def _smoothstep(e0, e1, x):
    if e1 == e0:
        return 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# ============================================================
# BRZEG — nieregularna bryła
# ============================================================

def coast_radius_at(angle_rad):
    """
    Promień wyspy dla danego kąta. Szum próbkowany NA OKRĘGU,
    więc zawija się bezszwowo — zero widocznego szwu przy 0/360.
    """
    cx, cy = math.cos(angle_rad), math.sin(angle_rad)
    lobes = fbm(cx * COAST_LOBE_SCALE + 11.0,
                cy * COAST_LOBE_SCALE - 7.0, 3)
    coves = fbm(cx * COAST_COVE_SCALE - 23.0,
                cy * COAST_COVE_SCALE + 41.0, 3)
    r = COAST_RADIUS * (1.0 + COAST_LOBE_AMP * lobes + COAST_COVE_AMP * coves)
    return r


def land_mask(x, y):
    """1.0 = ląd, 0.0 = woda. Miękka linia brzegowa."""
    d = math.hypot(x, y)
    if d < 1e-6:
        return 1.0
    a = math.atan2(y, x)
    r = coast_radius_at(a)
    return 1.0 - _smoothstep(r - SHORE_FALLOFF * 0.5,
                             r + SHORE_FALLOFF * 0.5, d)


def coast_distance(x, y):
    """Ile studs do linii brzegowej (dodatnie = w głąb lądu)."""
    d = math.hypot(x, y)
    a = math.atan2(y, x) if d > 1e-6 else 0.0
    return coast_radius_at(a) - d


# ============================================================
# OBOZOWISKA
# ============================================================

def camp_pos(angle_deg, frac):
    a = math.radians(angle_deg)
    r = coast_radius_at(a) * frac
    return Vector((math.cos(a) * r, math.sin(a) * r))


def all_camps():
    out = []
    for ang, fam in zip(RAY_ANGLES, RAY_FAMILIES):
        out.append((fam, camp_pos(ang, CAMP_DIST_FRAC), CAMP_RADIUS))
    return out


def beach_camp():
    return camp_pos(BEACH_ANGLE, BEACH_CAMP_DIST_FRAC)


def camp_flatten(x, y):
    """Polany obozowisk wtopione łagodnie. Zwraca (waga, wysokosc)."""
    p = Vector((x, y))
    best_w, best_h = 0.0, 0.0

    for _fam, c, rad in all_camps():
        d = (p - c).length
        w = 1.0 - _smoothstep(rad, rad + CAMP_FLATTEN_FALLOFF, d)
        if w > best_w:
            best_w, best_h = w, JUNGLE_BASE - 4.0

    bc = beach_camp()
    d = (p - bc).length
    w = 1.0 - _smoothstep(BEACH_CAMP_RADIUS,
                          BEACH_CAMP_RADIUS + CAMP_FLATTEN_FALLOFF, d)
    if w > best_w:
        best_w, best_h = w, BEACH_HEIGHT + 2.0

    return best_w, best_h


# ============================================================
# WYSOKOŚĆ
# ============================================================

def height_at(x, y):
    mask = land_mask(x, y)
    if mask <= 0.001:
        return SEA_LEVEL - 10.0

    relief = fbm(x * RELIEF_SCALE, y * RELIEF_SCALE, 4) * RELIEF_AMP
    h = JUNGLE_BASE + relief

    # skalisty rdzeń — landmark, łagodny, chodliwy
    core_d = math.hypot(x, y)
    core_w = 1.0 - _smoothstep(CORE_RADIUS * 0.35, CORE_RADIUS, core_d)
    if core_w > 0.0:
        rough = fbm(x * CORE_ROUGH_SCALE + 300.0,
                    y * CORE_ROUGH_SCALE - 200.0, 3) * CORE_ROUGH_AMP
        h += core_w * (CORE_ROCK_HEIGHT + rough)

    # plaża — pas piachu wzdłuż CAŁEGO brzegu
    cd = coast_distance(x, y)
    beach_w = 1.0 - _smoothstep(0.0, BEACH_WIDTH, max(0.0, cd))
    h = _lerp(h, BEACH_HEIGHT, beach_w)

    # polany
    cw, ch = camp_flatten(x, y)
    if cw > 0.0:
        h = _lerp(h, ch, cw)

    # zejście do wody
    h = _lerp(SEA_LEVEL - 10.0, h, mask)
    return h


# ============================================================
# GĘSTOŚĆ DŻUNGLI — tu żyje gwiazda
# ============================================================

def dist_to_segment(p, a, b):
    ab = b - a
    ap = p - a
    denom = ab.length_squared
    if denom < 1e-9:
        return ap.length
    t = max(0.0, min(1.0, ap.dot(ab) / denom))
    return (p - (a + ab * t)).length


def density_at(x, y):
    """0..1 — ile drzew. Gwiazda to przecinki, nie kontur lądu."""
    if land_mask(x, y) <= 0.01:
        return 0.0

    p = Vector((x, y))
    origin = Vector((0.0, 0.0))
    d = DENSITY_BASE

    # ścieżki: środek -> każde obozowisko + plaża -> środek
    targets = [c for _f, c, _r in all_camps()] + [beach_camp()]
    for t in targets:
        sd = dist_to_segment(p, origin, t)
        w = 1.0 - _smoothstep(PATH_WIDTH, PATH_WIDTH + PATH_SOFT, sd)
        if w > 0.0:
            d = min(d, _lerp(DENSITY_BASE, DENSITY_PATH, w))

    # polany obozowisk
    for _fam, c, rad in all_camps():
        w = 1.0 - _smoothstep(rad * 0.7, rad + 60.0, (p - c).length)
        if w > 0.0:
            d = min(d, _lerp(DENSITY_BASE, DENSITY_CAMP, w))

    bc = beach_camp()
    w = 1.0 - _smoothstep(BEACH_CAMP_RADIUS * 0.7,
                          BEACH_CAMP_RADIUS + 60.0, (p - bc).length)
    if w > 0.0:
        d = min(d, _lerp(DENSITY_BASE, DENSITY_CAMP, w))

    # piach — drzewa nie rosną na plaży
    cd = coast_distance(x, y)
    bw = 1.0 - _smoothstep(0.0, BEACH_WIDTH * 1.15, max(0.0, cd))
    if bw > 0.0:
        d = min(d, _lerp(DENSITY_BASE, DENSITY_BEACH, bw))

    # skała — rzadziej, ale korzenie Mchu zostają
    core_d = math.hypot(x, y)
    rw = 1.0 - _smoothstep(CORE_RADIUS * 0.3, CORE_RADIUS * 0.9, core_d)
    if rw > 0.0:
        d = min(d, _lerp(DENSITY_BASE, DENSITY_ROCK, rw))

    # naturalne gęstwiny i przerzedzenia
    n = fbm(x * DENSITY_NOISE_SCALE + 55.0,
            y * DENSITY_NOISE_SCALE - 33.0, 3)
    d = max(0.0, min(1.0, d + n * DENSITY_NOISE_AMP))
    return d


# ============================================================
# MESH (podgląd w Blenderze)
# ============================================================

def build_terrain():
    name = "Wyspa_Terrain"
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)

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
            row.append(bm.verts.new((x, y, height_at(x, y))))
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
# MARKERY
# ============================================================

def place_marker(name, loc, tag):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'
    e.empty_display_size = 30.0
    e.location = loc
    e["rbx_tag"] = tag
    bpy.context.collection.objects.link(e)
    return e


def place_markers():
    made = [place_marker("Core_Mech_01", (0, 0, height_at(0, 0)), "Core_Mech")]

    for idx, (fam, c, _rad) in enumerate(all_camps()):
        z = height_at(c.x, c.y)
        if fam == "Expedition":
            made.append(place_marker("Zone_Expedition_04",
                                     (c.x, c.y, z), "Zone_Expedition"))
            for sub, dx, dy in (("Camp", 0, 0), ("Journal", 18, 12),
                                ("Camera", 34, -8), ("Remains", 46, 26)):
                px, py = c.x + dx, c.y + dy
                made.append(place_marker(f"Expedition_{sub}_01",
                                         (px, py, height_at(px, py)),
                                         f"Expedition_{sub}"))
            continue

        made.append(place_marker(f"Zone_{fam}_{idx+1:02d}",
                                 (c.x, c.y, z), f"Zone_{fam}"))
        ent = c * 0.9
        made.append(place_marker(f"Lair_Entrance_{fam}_{idx+1:02d}",
                                 (ent.x, ent.y, height_at(ent.x, ent.y)),
                                 "Lair_Entrance"))
        pit = c * 1.06
        made.append(place_marker(f"PigmentPit_{fam}_{idx+1:02d}",
                                 (pit.x, pit.y, height_at(pit.x, pit.y)),
                                 "PigmentPit"))

    bc = beach_camp()
    made.append(place_marker("CampFire_01", (bc.x, bc.y,
                                             height_at(bc.x, bc.y)), "CampFire"))
    made.append(place_marker("Extraction_01", (bc.x + 40, bc.y + 25,
                                               height_at(bc.x + 40, bc.y + 25)),
                             "Extraction"))

    for k in range(6):
        a = math.radians(k * 60.0 + 15.0)
        tx = math.cos(a) * TUNNEL_RING_RADIUS
        ty = math.sin(a) * TUNNEL_RING_RADIUS
        made.append(place_marker(f"TunnelMouth_{k+1:02d}",
                                 (tx, ty, height_at(tx, ty)), "TunnelMouth"))
    return made


def export_markers():
    """Wypluwa markers.json obok PNG-ow — kontrakt tagow dla Studio.
    meta = odcisk generacji (czytany Z ZYWYCH globali modulu, nie wpisany):
    kazda przyszla sesja porownuje meta z terenem zamiast zgadywac.
    x,y,z = surowe wspolrzedne Blendera (Z-up). Studio robi swoja
    konwersje osi + raycast na Y. Terrain odfiltrowany: to mesh gruntu,
    nie punktowy marker."""
    import json
    import datetime
    # matrix_world jest leniwy: tuz po utworzeniu empties bywa zerowy,
    # dopoki depsgraph sie nie przeliczy. Wymusz update przed odczytem.
    bpy.context.view_layer.update()
    markers = []
    for obj in bpy.data.objects:
        tag = obj.get("rbx_tag")
        if tag and tag != "Terrain":
            loc = obj.matrix_world.translation
            markers.append({
                "name": obj.name,
                "tag": tag,
                "x": round(float(loc.x), 3),
                "y": round(float(loc.y), 3),
                "z": round(float(loc.z), 3),
            })
    markers.sort(key=lambda o: (o["tag"], o["name"]))
    payload = {
        "meta": {
            "seed": SEED,
            "island_size": ISLAND_SIZE,
            "coast_lobe_scale": COAST_LOBE_SCALE,
            "coast_lobe_amp": COAST_LOBE_AMP,
            "coast_cove_scale": COAST_COVE_SCALE,
            "coast_cove_amp": COAST_COVE_AMP,
            "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        },
        "markers": markers,
    }
    path = EXPORT_DIR + "markers.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"[+] markers.json: {len(markers)} markerow + meta (seed {SEED}) -> {path}")
    return payload


# ============================================================
# EKSPORT PNG
# ============================================================

def _export_png(name, filename, res, fn, normalize=True):
    if name in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[name])
    img = bpy.data.images.new(name, width=res, height=res,
                              float_buffer=True, is_data=True)

    half = ISLAND_SIZE * 0.5
    grid, lo, hi = [], 1e9, -1e9
    for j in range(res):
        row = []
        for i in range(res):
            x = -half + (i / (res - 1)) * ISLAND_SIZE
            y = -half + (j / (res - 1)) * ISLAND_SIZE
            v = fn(x, y)
            lo, hi = min(lo, v), max(hi, v)
            row.append(v)
        grid.append(row)

    span = (hi - lo) or 1.0
    px = []
    for j in range(res):
        for i in range(res):
            v = (grid[j][i] - lo) / span if normalize else grid[j][i]
            px.extend([v, v, v, 1.0])

    img.pixels = px
    img.filepath_raw = EXPORT_DIR + filename
    img.file_format = 'PNG'
    img.save()
    return lo, hi


# ============================================================
# RUN
# ============================================================

def main():
    print("=" * 62)
    print("WYSPA / KANIBALE — generator v2 (bryła + mapa gęstości)")
    print("=" * 62)

    t = build_terrain()
    print(f"[+] Teren: {len(t.data.vertices)} vertów, "
          f"{ISLAND_SIZE:.0f}x{ISLAND_SIZE:.0f} studs")

    m = place_markers()
    print(f"[+] Markery: {len(m)}")

    export_markers()

    hlo, hhi = _export_png("Wyspa_Heightmap", "wyspa_heightmap.png",
                           HEIGHTMAP_RES, height_at)
    print(f"[+] Heightmapa: {EXPORT_DIR}wyspa_heightmap.png")
    print(f"[+] Wysokości: {hlo:.1f} .. {hhi:.1f} studs")
    print(f"[i] Import Studio: Size ({ISLAND_SIZE:.0f}, "
          f"{hhi - hlo:.0f}, {ISLAND_SIZE:.0f})")

    dlo, dhi = _export_png("Wyspa_Density", "wyspa_density.png",
                           DENSITY_RES, density_at, normalize=False)
    print(f"[+] Gęstość: {EXPORT_DIR}wyspa_density.png  "
          f"(zakres {dlo:.2f}..{dhi:.2f})")

    # promień brzegu — kontrola nieregularności
    rr = [coast_radius_at(math.radians(a)) for a in range(0, 360, 10)]
    print(f"[i] Promień brzegu: {min(rr):.0f} .. {max(rr):.0f} studs "
          f"(zmienność {max(rr)-min(rr):.0f})")
    print("=" * 62)

    global RESULT
    RESULT = {
        "verts": len(t.data.vertices),
        "markers": len(m),
        "height_min": round(hlo, 1),
        "height_max": round(hhi, 1),
        "coast_min": round(min(rr)),
        "coast_max": round(max(rr)),
    }


main()
