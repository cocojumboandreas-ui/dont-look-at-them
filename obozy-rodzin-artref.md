# Obozy 4 rodzin — brief pod AI-referki i budowę kitów

Cel dokumentu: dać opisy, z których **AI wygeneruje obrazy referencyjne**, a te obrazy
**maksymalnie pomogą modelować MeshParty** (styl jak kit bazy: mid-poly stylized, bevel
robi styl, nie polycount; 1 mesh = 1 kolor; Material+Color z manifestu, insert anchored).

Źródło lore: `cztery-rodziny.md`, `dziennik.md`. Marker legowisk w `markers.json`
(`Lair_Entrance_Ochra/Popiol/Sol`, plus `Core_Mech`).

---

## KANONICZNE REFERKI (ChatGPT, 30 lip 2026) — w `io/bridge/`

Cztery dioramy obozów są teraz kanonem kierunku. To **całe obozy**, nie pojedyncze bryły —
z kitu buduję hero-MeshParty, a detal idzie silnikiem (Material/Decal/Particle/Terrain), nie geometrią.

| Obraz | Rodzina | Hero-bryły do wymodelowania (reszta = material/decal/particle/teren) |
|---|---|---|
| `...22_39_04 (1).png` | 🟠 Ochra | kopuła-ul (2–3 rozmiary), łukowe wejście-doorway w kopule, **dół z pigmentem** (rim+misa), miski/dzbany (1 prop, duplikowany), schody-clay, tarasowy kopiec = teren |
| `...22_39_04 (2).png` | ⚫ Popiół | **pyre** z misą ognia (hero), spalone drzewo-szpikulec (1 mesh, rozstawiany), szałas z bali, palisada-bal, kopiec kości (decal/prop), żar=particle |
| `...22_39_04 (3).png` | ⚪ Sól | iglica-kryształ (2–3 rozmiary), **nisza z mumią** (ostry łuk + owinięta figura), namiot centralny, ołtarzyk-slaby, popękana posadzka=decal |
| `...22_39_05 (4).png` | 🟢 Mech | **łuk korzeni** nad wejściem (hero), kopuła z mchu/korzeni (2 rozmiary), plecionka-korzeń (1 mesh), strumień=teren/woda, mech=Material, grzyby=particle |

Zasada skali z Ochry (zbudowane): wejście monumentalne ~26 szer. W dioramie Ochry wejścia to
raczej **łukowe doorwaye w kopcu**, nie wolnostojąca brama — patrz nota niżej przy Ochrze.

---

## 0. Jak robić obrazy, żeby POMOGŁY w modelowaniu

Do każdego promptu doklejaj ten „modeling-ref" ogon (albo trzymaj się zasad):

> **styl:** stylized mid-poly 3D game asset, Roblox-style, clean chunky readable forms,
> soft rounded bevels, low detail, matte material
> **kadr:** 3/4 front orthographic view, eye level, whole structure fully in frame, centered
> **tło:** plain flat neutral grey background, isolated single object, no environment clutter
> **światło:** soft even studio lighting, minimal shadows
> **NIE:** no people, no text, no logos, no extreme perspective, no fog, no tiny fiddly detail,
> not photorealistic

Dwa typy obrazów na rodzinę:
1. **Establishing (nastrój obozu)** — 1 szт., żebyśmy zgadzali się co do klimatu/palety.
2. **Izolowana hero-struktura** — PO JEDNYM na każdy mesh z kitu. To jest to, co realnie
   modeluję. Im czystsza sylwetka i mniej scenografii, tym lepiej.

Zasady, które i tak wymuszam w kicie (dobrze, jak ref je respektuje):
- czytelna, prosta **sylwetka** — bryła rozpoznawalna z daleka;
- **rounded/organic vs sharp/crystalline** to główny nośnik tożsamości rodzin — trzymajmy kontrast;
- skala w studach podana niżej (postać ~5 studów); wejścia ~12–16 wys.

---

## 🟠 OCHRA — *Liczni*  (rodzina tutorialowa)

**Esencja:** gliniana wioska wlepiona w nadmorskie klify. Ciepła ochra, wszystko lepione
ręką, obłe, bez ostrych krawędzi. Tłoczno, komunalnie, dużo małych kopulastych chat.
W środku **dół z pigmentem** (pomarańczowa maź). „Liczni" = gęsto, dużo wiszących masek.

**Prompt — establishing:**
> A clay village of ochre adobe huts built into and onto coastal cliffs, many small
> rounded beehive-dome dwellings clustered close together, a central sunken pigment pit
> of orange paste, hand-shaped smooth clay, warm sun-baked terracotta, tribal, crowded.
> `+ modeling-ref ogon`

**Prompt — hero-struktury (po jednej izolowanej):**
- `Ochra_Lair_Entrance` (ZROBIONE): clay battered portal doorway into a cliff, two thick
  tapered clay pillars wider at the base, heavy clay lintel, rounded clay hump on top,
  smooth hand-shaped adobe.
- `Ochra_Hut_dome`: single round clay beehive dome hut, low doorway, smooth adobe walls,
  small, squat, organic.
- `Ochra_Pigment_Pit`: circular sunken clay basin with a raised hand-shaped rim, filled
  with thick orange pigment paste, ground-level ritual pit.
- `Ochra_Mask_Rack`: a leaning clay/wood rack hung with many identical smooth featureless
  clay masks, "numerous" motif.

**Do kitu (MeshParty):** Lair_Entrance ✓ · Hut_dome (2 warianty rozmiaru) · Pigment_Pit ·
Mask_Rack · Fire_Ring (niski komunalny krąg).
**Paleta RGB:** ochra `200,140,70` · terakota `150,90,45` · spieczona jasna `225,190,140`.
**Roblox Material:** `Sandstone` (główny), akcenty `Ground`/`Slate`.
**Sylwetka/skala:** obłe, bulwiaste, stackowane; chata ~ 12⌀×10 wys; wejście 26×24.

---

## ⚫ POPIÓŁ — *Czyści*

**Esencja:** zwęglone czarne belki i szare kopce popiołu w spalonym lesie / na polu
wulkanicznym. Zawsze przy ogniu. Centralny **stos obrzędowy**. Dym. Kość-biały popiół
kontra węgiel. Ceremonialni, powolni, „widowiskowi".

**Prompt — establishing:**
> A burnt cannibal camp of charred black timber and grey ash mounds in a scorched forest,
> a tall central ceremonial pyre with a fire bowl, drifting smoke, bone-white ash against
> charcoal-black wood, ember-orange glow, volcanic ground, solemn and ritual.
> `+ modeling-ref ogon`

**Prompt — hero-struktury:**
- `Popiol_Lair_Entrance`: archway of charred burnt tree trunks leaning together over a
  dark opening, cracked blackened bark, ash-caked.
- `Popiol_Pyre`: tall stacked pyre of charred logs with a raised stone-and-ash fire bowl
  on top, ceremonial, vertical.
- `Popiol_Ash_Mound`: a smooth conical grey ash burial mound, bone-white, low.
- `Popiol_Totem`: a charred wooden totem post hung with blackened burnt-wood masks, smoke-stained.

**Do kitu:** Lair_Entrance · Pyre (hero) · Ash_Mound (2 rozmiary) · Totem · Wood_Drying_Rack.
**Paleta RGB:** węgiel `40,38,40` · popiół szary `120,118,120` · żar `220,90,30` · kość-popiół `210,205,195`.
**Roblox Material:** `Slate`/`Basalt` (węgiel), `Sand`/`Ground` (popiół), akcent świecący na żar.
**Sylwetka/skala:** kanciaste, spalone szpikulce, pionowy stos; pyre ~ 8⌀×22 wys.

---

## ⚪ SÓL — *Heretycy*  (najtrudniejsza infiltracja, matriarchat)

**Esencja:** biała krystaliczna architektura z solnej skorupy na oślepiających solniskach
i w jaskiniach solnych. Ostre, popękane, geometryczne fasety. Zmumifikowani zmarli stoją
w niszach (endgame-zdjęcie). Cisza, czujność, surowość. **Ostre — przeciwieństwo obłej Ochry.**

**Prompt — establishing:**
> A white crystalline salt-crust cannibal camp on a blinding salt flat, angular faceted salt
> formations and columns, cracked salt-pan floor, mummified wrapped figures standing in salt
> alcoves, austere, matriarchal, sharp geometric crystalline architecture, pale and cold.
> `+ modeling-ref ogon`

**Prompt — hero-struktury:**
- `Sol_Lair_Entrance`: sharp crystalline salt cave mouth, faceted white salt slabs framing a
  dark opening, angular, jagged crystal edges (NOT rounded).
- `Sol_Mummy_Niche`: an upright wrapped mummified figure standing in a carved salt-crust alcove,
  pale, austere.
- `Sol_Salt_Pillar`: a tall faceted crystalline salt column, angular, translucent white.
- `Sol_Altar`: a matriarch's altar of stacked flat salt slabs, sharp-edged, ceremonial.

**Do kitu:** Lair_Entrance · Salt_Pillar (2–3 warianty) · Mummy_Niche · Altar · Cracked_Floor_Tile.
**Paleta RGB:** sól biała `235,235,228` · cień błękitno-szary `200,210,215` · kryształ `245,248,250` · halit róż `230,205,205`.
**Roblox Material:** `Glacier`/`Ice` lub biały `Sandstone`; krystaliczność robimy **geometrią** (fasety), nie teksturą.
**Sylwetka/skala:** ostre fasety, kanciaste kolumny; filar ~ 4⌀×18 wys; wejście ostre 24×22.

---

## 🟢 MECH — *Pierwsi*  (prawie niewidzialni, tunele)

**Esencja:** omszałe, porośnięte porostem korzeniowe tunele wchodzące w głąb wyspy. Żywe,
plecione z korzeni struktury. Ledwo widoczne, wkopane w ziemię, zielone i wilgotne.
Boją się otwartego nieba → **niski, rozłożysty profil, przy ziemi.**

**Prompt — establishing:**
> An overgrown moss-and-lichen cannibal warren of woven-root tunnel mouths burrowing into
> the earth, half-buried mossy mound dwellings, living root-woven arches, damp deep green,
> lichen and fungus, low to the ground, hidden, organic and tangled.
> `+ modeling-ref ogon`

**Prompt — hero-struktury:**
- `Mech_Tunnel_Entrance`: an arch of thick woven tree roots covered in moss over a dark tunnel
  mouth going into the ground, tangled, low, earthy.
- `Mech_Mound_Dwelling`: a low half-buried dome dwelling covered in moss and lichen, barely
  rising from the ground.
- `Mech_Root_Totem`: a totem woven from living roots, hung with a mossy woven-root mask, organic.
- `Mech_Fungus_Cluster`: a cluster of pale bioluminescent mushrooms/lichen shelves, subtle green glow.

**Do kitu:** Tunnel_Entrance (hero) · Mound_Dwelling (2 rozmiary) · Root_Totem · Fungus_Cluster · Root_Curtain.
**Paleta RGB:** mech `70,95,45` · korzeń brąz `55,40,30` · porost jasny `150,165,110` · mokre ciemne `35,45,35`.
**Roblox Material:** `LeafyGrass`/`Grass` (mech), `Wood` (korzenie), `Ground`; akcent świecący na grzyby.
**Sylwetka/skala:** niskie, rozłożyste, poplątane; łuk tunelu szeroki i niski ~ 20 szer×12 wys.

---

## Graf tożsamości wizualnej (żeby rodziny się nie zlewały)

| Rodzina | Kształt | Materiał | Kolor | Jedno słowo |
|---|---|---|---|---|
| Ochra | obłe, lepione | Sandstone | ciepła ochra | *tłum* |
| Popiół | spalone, kanciaste, pionowe | Slate/węgiel | czerń+żar | *ogień* |
| Sól | ostre fasety, krystaliczne | Ice/biel | zimna biel | *kryształ* |
| Mech | niskie, poplątane, przy ziemi | Grass/korzeń | wilgotna zieleń | *ziemia* |

Kontrast **Ochra(obłe) ↔ Sól(ostre)** i **Popiół(pionowe/suche) ↔ Mech(niskie/wilgotne)**
to najtańszy sposób, żeby cztery obozy czytały się jako cztery rodziny, nie cztery skiny.
