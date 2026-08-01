--!strict
-- ProgressionCatalog — DANE warunku zwyciestwa (model B: trwale przetrwanie).
-- Numbers/definitions only; mechanizm sledzenia jest w ProgressionService.
-- Zrodlo prawdy o TYM, CO trzeba skompletowac, zeby gra sie skonczyla (FABULA §warunek):
--   1) indeks roslin  2) 12 typow kanibali (4 rodziny × 3 kategorie)
--   3) 6 udokumentowanych akcji  4) rzeczy pilota (kluczyki + krotkofalowka)
--
-- UWAGA: nazwy KATEGORII i lista ROSLIN to zawartosc projektowa Andreasa (patrz
-- DO_DECYZJI). Ponizej wartosci PROWIZORYCZNE tak dobrane, zeby model danych i
-- serwis dzialaly i liczyly postep — do wymiany bez zmian w kodzie serwisu.

local ProgressionCatalog = {}

-- 4 rodziny (zgodne z PigmentConfig / obozami)
ProgressionCatalog.FAMILIES = { "Ochra", "Popiol", "Sol", "Mech" }

-- 3 kategorie kanibali = KLUCZE kart dziennika (JournalConfig.types bez "Legowisko",
-- ktore jest miejscem nie kanibalem), tak by 12 typow postepu pokrywalo sie 1:1 z
-- fotografowanymi kartami i atrybutem CardType kanibali w obozach.
-- Andreas §5: "Czlonek / Szaman / Glowa rodziny". UWAGA: w danych nie ma karty
-- "Szaman" — istnieje "Rytual" (to ta karta, szaman = wizualnie zdobiony kanibal
-- Glowa). Uzyto istniejacego klucza "Rytual" zgodnie z jego POWODEM ("bo tam juz
-- istnieja"); do potwierdzenia/nadpisania (patrz DO_DECYZJI §5).
ProgressionCatalog.CATEGORIES = { "Czlonek", "Rytual", "Glowa" }

-- 12 typow = FAMILIES × CATEGORIES. Klucz typu = "Rodzina/Kategoria".
function ProgressionCatalog.typeKey(family: string, category: string): string
	return family .. "/" .. category
end

function ProgressionCatalog.allTypeKeys(): { string }
	local out = {}
	for _, fam in ProgressionCatalog.FAMILIES do
		for _, cat in ProgressionCatalog.CATEGORIES do
			table.insert(out, ProgressionCatalog.typeKey(fam, cat))
		end
	end
	return out -- 12
end

-- 6 akcji do udokumentowania (KANON — FABULA §warunek). Klucz + etykieta.
ProgressionCatalog.ACTIONS = {
	{ key = "koczowanie", label = "koczowanie w mini obozie" },
	{ key = "obchody", label = "obchody" },
	{ key = "walki_rodzin", label = "walki miedzy rodzinami" },
	{ key = "straz_bramy", label = "stanie na strazy przy bramach" },
	{ key = "obrzedy", label = "obrzedy" },
	{ key = "czczenie_bozkow", label = "czczenie bozkow" },
}

-- Rzeczy pilota (KANON — warunek ekstrakcji i 4. filar).
ProgressionCatalog.PILOT_ITEMS = { "kluczyki", "krotkofalowka" }

-- Indeks roslin. PROWIZORYCZNA lista — docelowa liczba/gatunki to projekt Andreasa.
-- Postep liczy sie jako odkryte / #PLANTS, wiec podmiana listy nie rusza serwisu.
ProgressionCatalog.PLANTS = {
	"plant_01", "plant_02", "plant_03", "plant_04", "plant_05",
	"plant_06", "plant_07", "plant_08", "plant_09", "plant_10",
}

return ProgressionCatalog
