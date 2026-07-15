# WYSPA / KANIBALE — kontekst dla sesji CC

> Wklej ten plik na start każdej nowej sesji Claude Code.
> Aktualny na: 15.07.2026, po zbudowaniu terenu i lasu z partów.

---

## 1. Czym jest projekt

Co-op horror extraction na Roblox, 2-4 graczy, runy po ~20 min.
Gracze to badacze rozbici na wyspie z czterema rodzinami kanibali.
Malujesz się pigmentem rodziny → wchodzisz do legowiska → fotografujesz
→ uciekasz. Glina schnie = zegar. Dziennik zdjęć = trwała progresja.

**Etap: budowa mapy.** Gameplay jeszcze nie istnieje.

---

## 2. Stan na teraz

| element | stan |
|---|---|
| Teren | ✅ zbudowany w Studio, wariant C, zweryfikowany |
| Kit dżungli | ✅ 10 modeli FBX wygenerowanych i wgranych jako MeshParty |
| Las | ⚠️ 13 666 drzew z PARTÓW (placeholder), do podmiany na meshe |
| Streaming | ✅ ustawiony ręcznie (NotScriptable, patrz miny) |
| Pomiar FPS | ❌ tylko z trybu edycji (15 FPS) — bezwartościowy |

---

## 3. Infrastruktura

**Most do Blendera:** addon TCP `127.0.0.1:9876`.
Przyjmuje `{"code": "..."}` + newline, wykonuje na wątku głównym Blendera,
zwraca `{"ok", "stdout", "result"}`. `result` bierze ze zmiennej `RESULT`.
Helper: `D:\RobloxProjects\io\bridge\wyspa_export\send_to_blender.py`

**Pliki:**
```
D:\RobloxProjects\io\bridge\wyspa_export\
  wyspa_v2.py           <- generator terenu (wariant C) — ŻYWY
  wyspa_heightmap.py    <- v1, MARTWY, nie ruszać
  wyspa_heightmap.png   <- heightmapa, wariant C
  wyspa_density.png     <- mapa gęstości dżungli, wariant C
  kit_dzungli.py        <- generator kitu
  kit\*.fbx             <- 10 modeli
  send_to_blender.py
```

**Assety w Robloxie:**
```
heightmapa = rbxassetid://111441438695399   (1024x1024, centerR 234)
density    = rbxassetid://140068298112243   (512x512,  centerR 31)
```
Decal z density **zostaje w Workspace** — czyta go rozstawianie drzew.

---

## 4. Wartości referencyjne (policzone niezależnie, NIE przeliczać)

**Teren:** SIZE (4000, 99, 4000), Position (0,0,0)
`h = -10.0 + (R/255) * 98.99`, brzeg 1113..1950 studs

**Markery** (Blender x,y → Studio x,z):
```
Sol         (-962,  962)  h=34
Popiol      ( 591,  844)  h=34
Ochra       (-908, -330)  h=34
Expedition  (1150, -418)  h=34
CampFire    (   0,-1345)  h=6
Core_Mech   (   0,    0)  h=80
TunnelMouth ×6            h=41..49
```
Zapas kampów od brzegu (min po 1440 kątach): Sol 458, Popiol 337,
Ochra 315, Expedition 232 — wszystkie na lądzie.

**Mapowanie PNG → świat:**
```lua
local u = (x + 2000) / 4000
local v = (2000 - z) / 4000   -- flip: Blender zapisuje bottom-up
```

**Kit dżungli** (614 tris łącznie):
```
Tree_Small_01/02   60 polys    Palm_01   40
Tree_Mid_01/02     80 polys    Bush_01   60
Tree_Tall_01/02   100 polys    Log_01    14 / Rock_01  20
```
Skala: 1 jednostka Blendera = 1 stud. Tree_Tall_02 ~52 studs wysokości,
Tree_Small_01 ~16.

---

## 5. MINY — każda kosztowała nas rundę

**BOM w PowerShellu.** `Set-Content -Encoding UTF8` (PS5) dopisuje U+FEFF
i Python wywala SyntaxError. Pliki .py zapisywać WYŁĄCZNIE przez:
```powershell
[System.IO.File]::WriteAllText($f, $txt, (New-Object System.Text.UTF8Encoding($false)))
```
Przy exec: `encoding="utf-8-sig"`.

**Timeout mostu.** Most ma własny limit czekania na wątek główny Blendera,
krótszy niż timeout socketu. Długie generacje (5+ min) ZAWSZE zwracają
`ok:false "Timeout waiting for Blender main thread"` — **to normalne**.
Blender kończy robotę w tle. Nie regeneruj, poluj na pliki wyjściowe.
Przepada tylko stdout i RESULT.

**Properties NotScriptable.** `StreamingMinRadius`, `StreamingTargetRadius`,
`StreamingIntegrityMode`, `ModelStreamingBehavior` — Luau ich NIE WIDZI
("nie jest członkiem"). Tylko ręcznie w panelu Properties. Ustawione już:
Min=256, Target=1024, Integrity=PauseOutsideLoadedArea, Model=Improved.

**Kamera w Studio.** Bez `CameraType = Scriptable` Studio nadpisuje
CurrentCamera i zrzuty wychodzą z losowego miejsca. Zawsze ustawiaj
Scriptable i **odczytaj LookVector z powrotem** przed strzałem.

**Flip pionowy.** Blender zapisuje piksele bottom-up, EditableImage czyta
top-down. Zawsze `v = (HALF - wz) / SIZE`.

**Upload zablokowany.** MCP nie ma auth (brak ROBLOX_OPEN_CLOUD_API_KEY
ani ROBLOSECURITY). Assety wgrywa Andreas ręcznie. **Nie próbuj obchodzić.**

**FPS z trybu edycji kłamie.** Studio renderuje całą mapę naraz, zero
streamingu i cullingu. Mierzyć WYŁĄCZNIE w playteście.

**Weryfikuj asset PRZED budową, nie po.** Straciliśmy godzinę na decalu
z nieaktualnego wariantu. Test dwupunktowy poniżej.

---

## 6. Test wariantu (gate przed każdą przebudową terenu)

Odczytaj z heightmapy dwa piksele:
```
punkt                wariant A   wariant C  <- ma być C
Sol    (-962, +962)      -5.0        34.0
lustro (-962, -962)      36.6       -10.0   (woda)
```
Te dwa mają wartości **odwrotne** w obu wariantach — kłamstwo niemożliwe.
CampFire NIE nadaje się na test (identyczny w obu, dlatego przepuścił błąd).

---

## 7. ZADANIE — dokończ, przerwane na 100% kontekstu

**A. Streaming** — ✅ zrobione ręcznie, weź na słowo (NotScriptable).

**B. Baseline playtest.**
`solo_playtest`, postać na `(325, ~44, 464)` — ścieżka do Popiołu.
FPS przez ~10 s, średnia. To baseline: **party + streaming**.

**C. Inwentaryzacja meshy.**
W Workspace/Asset Managerze 10 MeshPartów: Tree_Small_01/02,
Tree_Mid_01/02, Tree_Tall_01/02, Palm_01, Bush_01, Log_01, Rock_01.
- Odczytaj MeshId + Size, tabelka.
- **TEST SKALI:** Tree_Tall_02 ~52 studs, Tree_Small_01 ~16.
  Rozjazd → **STOP, zgłoś mnożnik, nie poprawiaj**.
- Przenieś do `ServerStorage/JungleTemplates`.
  `Anchored=true`, `RenderFidelity=Performance`, `CastShadow=false`,
  `CanCollide=true` (Tree_*, Rock_01, Log_01),
  `CanCollide=false` (Bush_01, Palm_01)

**D. Podmiana lasu.**
Wyczyść `Workspace/Jungle`, postaw od nowa tym samym algorytmem:
siatka 20 studs, density z decala 140068298112243, raycast w dół,
tylko materiał Grass, jitter ±8 studs.
Różnica: **jeden MeshPart** sklonowany z `ServerStorage/JungleTemplates`
zamiast 2 partów.
Wagi: Small 30% / Mid 45% / Tall 25%. Skala 0.85-1.15, obrót Y losowy,
przechył do 8°. Tag CollectionService `Jungle_Tree`. Batchuj pasami Z.
Oczekiwane: ~13 666 MeshPartów, 10 unikalnych MeshId.

**E. Pomiar "po" + raport.**
`solo_playtest`, ta sama pozycja, FPS ~10 s.
```
FPS edycja, party, bez streamingu    = 15   <- mamy
FPS playtest, party, ze streamingiem = ?    <- B
FPS playtest, meshe, ze streamingiem = ?    <- E
Instancji przed / po
```
Plus zrzut wzdłuż ścieżki i zrzut w bok w gęstwinę (Scriptable!).

---

## 8. Zasady współpracy

- **Kontrakt tagów jest święty.** Kod nigdy nie szuka po nazwie ani
  hierarchii — tylko po tagach CollectionService / `rbx_tag`.
- **Nie ruszaj logiki generatora** (`height_at`, `land_mask`,
  `density_at`) bez wyraźnej zgody. Parametry są na górze pliku.
- **Diff przed wysyłką.** Zawsze.
- **Rozbieżność → zgłoś, nie poprawiaj.** Ostatnie trzy razy, gdy CC
  zgłosił zamiast poprawić, miał rację i uratował projekt.
- **Nie używaj braku efektu jako dowodu efektu.** "Zakres identyczny
  po refaktorze" to dokładnie to, co widać, gdy edycja nie zrobiła nic.
- Nie interpretuj "zrób lepiej". Czekaj na liczby.
- Skala 1:1, 1 jednostka Blendera = 1 stud, zero konwersji.
