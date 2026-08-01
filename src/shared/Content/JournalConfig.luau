--!strict
-- JournalConfig — the collection. What a photo IS as data (Roblox can't persist a
-- real screenshot here — Open Cloud upload is auth-locked), so a "photo" is a CARD:
-- family + subject type + quality + time. The journal is a grid of slots; an empty
-- slot is a silhouette, a taken one fills with the family colour. (doc #3)
--
-- id format: "<Family>_<Type>", e.g. "Popiol_Czlonek". Shared by server (award +
-- persist) and client (draw the grid). One place to edit the whole collection.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PigmentConfig = require(ReplicatedStorage.Shared.Content.PigmentConfig)

local JournalConfig = {}

-- Families in column order. Colour reused from the clay so the journal and the
-- disguise speak the same visual language. Names are ASCII (codebase convention).
JournalConfig.families = {
	{ key = "Ochra", display = "Ochra", color = PigmentConfig.COLOR_OCHRA },
	{ key = "Popiol", display = "Popiol", color = PigmentConfig.COLOR_POPIOL },
	{ key = "Sol", display = "Sol", color = PigmentConfig.COLOR_SOL },
	{ key = "Mech", display = "Mech", color = PigmentConfig.COLOR_MECH },
}

-- Card types in row order. Only "Czlonek" is reachable today (every cannibal is a
-- plain member); the other three are reserved slots so the grid shows the shape of
-- what's missing from day one (the Pokedex hook). CardType attribute on a subject
-- overrides the default when those exist.
JournalConfig.types = {
	{ key = "Czlonek", display = "Czlonek" },
	{ key = "Legowisko", display = "Legowisko" },
	{ key = "Rytual", display = "Rytual" },
	{ key = "Glowa", display = "Glowa" },
}

JournalConfig.DEFAULT_TYPE = "Czlonek"

-- Quality tiers. Rank is what we store/compare (higher wins). Szkic still unlocks
-- the card — quality is prestige, never a gate (doc #3 sec 6).
JournalConfig.quality = {
	[1] = { key = "Szkic", display = "Szkic" },
	[2] = { key = "Wyrazne", display = "Wyrazne" },
	[3] = { key = "Doskonale", display = "Doskonale" },
}

-- Build the canonical card id.
function JournalConfig.cardId(family: string, cardType: string): string
	return family .. "_" .. cardType
end

-- Ordered list of every slot in the grid (family-major, type order within).
function JournalConfig.allCards(): { { id: string, family: string, cardType: string } }
	local out = {}
	for _, fam in JournalConfig.families do
		for _, t in JournalConfig.types do
			table.insert(out, {
				id = JournalConfig.cardId(fam.key, t.key),
				family = fam.key,
				cardType = t.key,
			})
		end
	end
	return out
end

-- Score a shot into a quality rank 1..3. MVP inputs: distance (closer is sharper)
-- and facing (a clean back shot frames the subject). Everything is legible: you
-- learn "close + from behind = best" without a meter. Extend with #objects / ritual
-- moment when those exist (doc #3: quality = distance, framing, objects, moment).
--   dist: studs to the subject   facing: dot(subjectLook, dirToPlayer), <=0.30 counts
function JournalConfig.Quality(dist: number, facing: number): number
	local rank = 1 -- Szkic
	if dist < 16 then
		rank = 2 -- Wyrazne
	end
	if dist < 9 and facing < -0.45 then
		rank = 3 -- Doskonale: close AND clearly from behind
	end
	return rank
end

return JournalConfig
