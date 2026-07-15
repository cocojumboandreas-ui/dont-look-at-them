# [👀] Nie patrz na nich / Don't Look At Them

Co-op horror extraction na Roblox, 2–4 graczy, runy ~20 min. Gracze to
badacze rozbici na wyspie z czterema rodzinami kanibali. Malujesz się
pigmentem rodziny → wchodzisz do legowiska → fotografujesz → uciekasz.
Glina schnie = zegar. Dziennik zdjęć = trwała progresja.

**Etap:** budowa mapy. Teren + las świerkowy + skażenie rodzin + spawn gotowe.
Gameplay jeszcze nie istnieje.

Roblox placeId: `84616283200792`

## Zawartość repo

| plik | co to |
|---|---|
| `CC_KONTEKST.md` | kontekst sesji — wklejać na start każdej sesji Claude Code |
| `cztery-rodziny.md`, `dziennik.md`, `petla-i-retencja.md` | dokumenty designu |
| `wyspa_v2.py` | **żywy** generator terenu (wariant C) dla Blendera |
| `wyspa_heightmap.py` | v1, martwy, nie ruszać |
| `kit_dzungli.py` | generator kitu roślinności |
| `send_to_blender.py` | most TCP do Blendera (`127.0.0.1:9876`) |
| `wyspa_heightmap.png` | heightmapa (1024×1024, wariant C) |
| `wyspa_density.png` | mapa gęstości lasu (512×512) |
| `wyspa_ksztalty.png` | mapa kształtów |
| `kit/*.fbx` | 13 modeli: Spruce ×6, Pine, Dead, Stump, Fern, Log, Rock, Scale_Ruler |
| `kopia.rbxl` | kopia place'a (pełny plik miejsca) |
| `build_snapshot.rbxm` | snapshot aktualnego buildu: Workspace/Forest, ServerStorage/ForestTemplates, SpawnLocation |

## Wartości referencyjne (policzone niezależnie — NIE przeliczać)

**Teren:** SIZE (4000, 99, 4000), Position (0,0,0), `h = -10.0 + (R/255) * 98.99`

**Assety Roblox:**
```
heightmapa = rbxassetid://111441438695399   (1024×1024, centerR 234)
density    = rbxassetid://140068298112243   (512×512,  centerR 31)
```

**Mapowanie PNG → świat:**
```lua
local u = (x + 2000) / 4000
local v = (2000 - z) / 4000   -- flip: Blender zapisuje bottom-up
```

**Markery (Blender x,y → Studio x,z):**
```
Sol         (-962,  962)  h=34      Popiol      ( 591,  844)  h=34
Ochra       (-908, -330)  h=34      Expedition  (1150, -418)  h=34
CampFire    (   0,-1345)  h=6       Core_Mech   (   0,    0)  h=80
```

## Kontrakt tagów CollectionService (święty — kod szuka po tagach, nie po nazwie)

```
Forest_Tree   drzewa (żywe świerki/sosny + skażone Dead + pniaki)
Forest_Fern   paprocie          Forest_Rock   skały (rdzeń Mchu)
Forest_Log    kłody
```

## Skala

1:1 — 1 jednostka Blendera = 1 stud. Zero konwersji.
Bramka linijki: MeshPart `Scale_Ruler` musi mieć Size = (10, 10, 10).
