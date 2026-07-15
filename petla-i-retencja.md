# Wyspa / Kanibale — pętla i retencja
### Dokument #1: rdzeń. Wszystko inne wynika z tego.
*wersja 2 — krew zastąpiona gliną (decyzja moderacyjna, 15.07.2026)*

---

## 0. Zasady nadrzędne

**Kolor jest kluczem. Ryzyko jest ceną wstępu.**
Gracz nie walczy, żeby wygrać. Zdobywa pigment, żeby **wejść tam, gdzie nie wolno**.

**Sugeruj, nie pokazuj.** Kanibalizm istnieje w kościach, rytuałach, śladach po uczcie i dźwiękach — nigdy w scenie jedzenia. To trzyma nas w **Moderate** zamiast **Restricted**, jest tańsze w produkcji i w horrorze działa mocniej niż dosłowność.

> **Dlaczego nie krew:** realistyczna krew z bliska (a smarowanie się nią to definicja „z bliska") = etykieta Restricted = wyłącznie gracze zweryfikowani wiekowo 18+. Odcięłoby to całą publiczność, pod którą projektujemy. Glina zachowuje 100% mechaniki i zeruje ryzyko.

Jeśli jakiś system nie wzmacnia tych dwóch zasad — wypada, niezależnie od tego, jak fajnie brzmi.

---

## 1. Pierwsze 60 sekund (to jest cała gra, w skrócie)

Roblox: gracz odpada w 30 sekund. Cała polityka czterech rodzin nie ma znaczenia, jeśli nie dowiezie się jej w pierwszej minucie. **Zero tutoriala tekstowego. Zero UI.**

| Czas | Co się dzieje |
|---|---|
| 0:00 | Wrak helikoptera, płonie, dym. Ekipa wstaje. Cisza, dżungla. |
| 0:20 | Pierwszy kanibal — samotny zwiadowca, pomalowany na **ochrę**. Skryptowane starcie. |
| 0:40 | Zostaje po nim rozbita misa z pigmentem. Jedyny prompt w grze: **pomaluj się**. |
| 0:50 | Skraj plaży: patrol ochrowej rodziny. Idą **prosto obok ciebie**. Nie atakują. |
| 1:00 | Na horyzoncie legowisko. Aparat w dłoni. Jedno zdjęcie. |

Sekunda 0:50 to **cała gra w jednym momencie**. To ma być thumbnail, to ma być pierwszy klip na TikToku, to ma być jedyna rzecz, którą gracz zapamięta z pierwszego runu.

> **Pierwszy run zawsze kończy się sukcesem.** Skryptowany, najłatwiejsza rodzina, ekstrakcja gwarantowana. Gracz musi raz poczuć pełną pętlę, zanim gra zacznie go karać.

---

## 2. Pętla runu (~20 min)

Sesja mobilna. Cztery fazy, każda ma inne tętno.

### Faza 1 — WYPOSAŻENIE (0–5 min) · *oddech*
Plaża, obóz, proste narzędzia, drewno, kamień. Bezpiecznie. Świadomie nudne — bez tego nie ma kontrastu.
**Decyzja gracza:** co bierzemy, kogo dziś fotografujemy.

### Faza 2 — ZDOBYCIE KLUCZA (5–10 min) · *napięcie rośnie*
Musisz zdobyć pigment **konkretnej** rodziny. Nie każdy — ten, do którego chcesz wejść.

**Dwie drogi — i to jest prawdziwa decyzja:**
- **Szybka i brudna:** dopadnij samotnego członka rodziny, weź jego misę z pigmentem. Kilka minut. Ale zostaje ciało — i ktoś je znajdzie.
- **Cicha i ryzykowna:** dojdź do ich **dołu z pigmentem** w głębi terytorium. Nikt nie ginie, nikt nie szuka. Ale idziesz tam bez kamuflażu.

**Ekonomia pigmentu:** jedna misa ≈ 2 graczy. Ekipa 4-osobowa potrzebuje **dwóch źródeł** — dwa razy więcej ekspozycji, zanim w ogóle wejdziecie.

### Faza 3 — INFILTRACJA (10–17 min) · *rdzeń*
Jesteś w środku. **Glina schnie.**
Im głębiej, tym cenniejsze zdjęcia. Im głębiej, tym dalej do wyjścia.

### Faza 4 — EKSTRAKCJA (17–20 min) · *hazard*
Zdjęcia liczą się **tylko jeśli wyjdziesz żywy**. Każde kolejne zdjęcie podnosi stawkę i kusi, żeby zostać jeszcze chwilę.
To jest ten sam extraction loop co w Brainrot Fighters — i ten sam kod.

---

## 3. Zegar gliny — silnik napięcia

**Glina schnie w ~5 minut.** To nie jest pasek UI. To **kolor na twoim ciele**, który blaknie, pęka i odpada płatami. Gracz widzi to na sobie i na kolegach.

- Świeża, mokra, nasycona → jesteś swój.
- Matowieje, pęka → patrole zatrzymują się, wpatrują, węszą.
- Odpadła → **jesteś obcym w środku legowiska.**

To jest horror wbudowany w pętlę, a nie jump scare. Strach nie jest wydarzeniem — jest **zegarem**.

### Push-your-luck: odnowienie
W legowisku są **misy z pigmentem**. Możesz się odświeżyć w środku.
Ale misa stoi w miejscu uczęszczanym. Każde przedłużenie pobytu zwiększa szansę, że nie wyjdziesz.

### Prawa gliny (twarde, nienegocjowalne)
1. **Kolor = klucz frakcyjny.** Nosisz ochrę → chodzisz po ochrze.
2. **Mieszane kolory = nie należysz do nikogo.** Nie da się nosić czterech rodzin naraz.
3. **Kolor widzą też inni.** Nosisz ochrę, widzi cię rodzina Popiołu → dla nich jesteś ochrą. Kamuflaż nie jest neutralny — **czyni cię uczestnikiem ich wojny.**

### Dlaczego to jest też najlepsza decyzja techniczna
Zero EditableImage. Zero atlasu UV. Zero limitu 8 obrazów. Zero permission gates na cudzych avatarach.
To **zamiana tekstury/koloru na MeshParcie + alpha fade na schnięcie**. Skrypt Blendera wypluwa 4 warianty i koniec. Cała warstwa ryzyka technicznego znika.

---

## 4. Retencja — 4 warstwy

Horror ma słabą retencję (one-and-done). Dlatego **żadna z tych warstw nie opiera się na strachu.**

### Warstwa 1 — DZIENNIK (progresja trwała)
Zdjęcia → wiedza → drzewo dziennika. Przeżywa śmierć, przeżywa run, przeżywa wszystko.
**Architektonicznie to złoto:** dane + UI. Zero replikacji placed parts, zero persystencji siatki. Najtańszy system w grze jest jednocześnie głównym systemem progresji.

### Warstwa 2 — PUSTE SLOTY (haczyk kolekcjonerski)
4 rodziny × rytuały, legowiska, hierarchia, tunele = kolekcja z **widocznymi dziurami**.
Kolekcja to najsilniejszy retention driver na Robloxie — ten sam mechanizm, który napędza Pokédex i całą ekonomię collect-and-upgrade. Gracz musi **widzieć, czego mu brakuje**.

### Warstwa 3 — WIEDZA = NOWE CZASOWNIKI, NIE LICZBY
Odblokowana wiedza **nigdy** nie daje +5 dmg. Daje nową możliwość.

> *Dowiadujesz się, że rodzina Popiołu boi się dźwięku kości → możesz robić grzechotki.*
> *Dowiadujesz się, kto jest matriarchinią rodziny Soli → wiesz, czyje ciało wywoła wojnę.*
> *Dowiadujesz się, gdzie leży dół z pigmentem Ochry → skracasz fazę 2 o połowę.*

Progresja zmienia **grę**, a nie statystyki. Gracz czuje, że **mądrzeje**, a nie że mu rośnie pasek. Tego nie da się kupić za Robuxy — i o to chodzi.

### Warstwa 4 — EKIPA (co-play)
Dziennik jest **per-gracz**. Kolega ma zdjęcia, których ty nie masz.
→ wymiana wiedzy → powód, żeby wejść razem → co-play signal, którego Roblox szuka w discovery.
Wracasz nie dlatego, że gra cię woła. Wracasz, bo **kolega jest online**.

---

## 5. Anty-churn (twarde reguły)

| Reguła | Dlaczego |
|---|---|
| Śmierć **nigdy** nie kasuje dziennika | Strata ma boleć, nie niszczyć |
| Śmierć kasuje **niezbankowane zdjęcia z runu** | Bez stawki nie ma hazardu |
| **Zero pay-to-win** — nigdy dłuższy zegar gliny za Robux | Nr 1 powód odejścia z gier Roblox |
| Run 20 min | Mobile. Sesja musi się zmieścić w autobusie |
| Pierwszy run = sukces | Gracz musi poznać pętlę, zanim dostanie po głowie |
| Update co 4–6 tygodni | Poniżej tego kurator i algorytm cię nie widzą |

---

## 6. Daily hook (powód, żeby wejść jutro)

Rotacja eventów z tabeli — **tanie w kodzie, drogie w retencji**:

> *Dziś rodzina Soli przygotowuje rytuał dziedziczenia.*
> Jedno zdjęcie w dzienniku dostępne **tylko dzisiaj**.

Pusty slot w kolekcji + okno czasowe = gracz wraca. To jest cały mechanizm, nie potrzeba nic więcej.

---

## 7. Fabuła jako mechanika (nie jako tekst)

**Oni nie jedzą z głodu. Jedzenie to dziedziczenie.**
Zjadasz kogoś → przejmujesz jego pamięć, umiejętności, imię. Cztery rodziny to cztery linie walczące o to, **czyja pamięć przetrwa**.

**Pigment to nie kamuflaż — to deklaracja, czyją pamięć nosisz.** Kolor mówi: należę do tej linii, moje wspomnienia trafią do nich. Dlatego pomalowanie się cudzym pigmentem jest dla nich zrozumiałe — a jednocześnie jest kradzieżą tożsamości.

I pointa, która spina wszystko:

> **Dla nich aparat to też jedzenie.** Zabranie czyjegoś obrazu = kradzież tej osoby.

Dlatego **fotografowanie jest w ich świecie aktem agresji** — i dlatego polują na ciebie tym ostrzej, im więcej masz zdjęć. Zdjęcia to nie licznik punktów. To **licznik zagrożenia**.

Ty, badacz, robisz dokładnie to samo co oni. Tylko obiektywem.

---

## 8. Otwarte ryzyka (do rozstrzygnięcia przed produkcją)

1. **Tuning: 5 min gliny vs 20 min runu.** Prawdopodobnie za sztywne. Do sprawdzenia na pionowym plastrze — możliwe, że glina powinna schnąć szybciej przy biegu/walce, a wolniej przy skradaniu. To jest jednocześnie okazja: **zegar reagujący na zachowanie** uczy gracza chodzić powoli.
2. **Legowisko musi być ciekawe w środku.** To największy koszt contentowy w całym projekcie. Jeśli w środku nie ma nic poza NPC, cała mechanika pigmentu jest pusta. Legowisko = rytuały, hierarchia, sceny, rzeczy do zobaczenia. Plan: kit modułów z Blendera + generator regułowy + **5–10 ręcznie rozstawionych „hero" propów per legowisko** (to można wyklikać w Studio, nie wymaga artysty — wymaga oka).
3. **Griefing przez wspólną reputację frakcji.** Jeden gracz może pogrzebać ekipę. Uznaję to za **feature** (napięcie społeczne = retencja i klipy), ale **musi być czytelnie zakomunikowane**, zanim się wydarzy — inaczej to nie napięcie, tylko frustracja.
4. **4 rodziny to koszt.** Ratuje nas AI LOD (pełna symulacja tylko dla rodziny przy graczach, reszta na zgrubnym modelu: stan, liczebność, nastawienie — zero pathfindingu). Realnie w danym momencie żyje **jedna** frakcja.
5. **Utrata „przemoc jest ceną wstępu".** Świadomy koszt zmiany na glinę. Kompensujemy tym, że dół z pigmentem leży w głębi terytorium — ceną zostaje **ryzyko**, tylko niekoniecznie trup.

---

## 9. Co dalej

Ten dokument to rdzeń. Następne w kolejności:

- **Dokument #2:** Cztery rodziny — kolory, kim są, dlaczego się nienawidzą, jak dziedziczą, co je odstrasza.
- **Dokument #3:** Dziennik — pełne drzewo progresji.
- **Dokument #4:** MVP — split Framework/Content, co przenosimy z Brainrot Fighters, co piszemy od zera.

**Progi decyzyjne pionowego plastra (4–6 tygodni, jedna rodzina, jedno legowisko):**
- D1 < ~25% lub sesja < 10 min → pętla jest zepsuta, **nie skalujemy contentu**.
- Brak organicznych klipów z momentu „patrol przechodzi obok" → hook nie działa, przeprojektować pierwsze 60 sekund.
