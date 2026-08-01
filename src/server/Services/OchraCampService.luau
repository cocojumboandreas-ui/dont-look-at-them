--!strict
-- OchraCampService — the Ochra camp is hand-built STATIC geometry (Workspace folder
-- Ochra_Camp: mound terrain, huts, palisade wall + skull-poles, central idol/altar/
-- bonfire, walkable gate + stairs). Unlike PopiolCampService it is NOT generated at
-- runtime, so nothing registered its forest hole. Two jobs:
--   1) punch the CLEARING so the client-rendered forest stops drawing trees on the mound,
--   2) stand a guard ring around the central idol/altar (Ochra = oboz premierowy; jako
--      jedyna nie miala kanibali — domkniecie TODO, jak w Sol/Popiol/Mech).

local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local OchraCampService = ServiceRegistry.register({ Name = "OchraCampService" })

-- Ochra camp center (Lair_Entrance_Ochra site) + radius covering the whole ~490-stud
-- mound with a small margin so no trunk clips the palisade rim.
local CENTER = Vector3.new(-1429, 0, -520)
local RADIUS = 510

-- Ritual focus = central altar/idol (zmierzone w placu: oltarz ~(-1434,-518), idol
-- tuz obok). Straz krazy wokol tego, twarza do srodka — z zewnatrz fotografujesz plecy,
-- w srodku ryzykujesz twarze (ta sama zasada co w pozostalych obozach).
local ALTAR_X, ALTAR_Z = -1434, -518
local GUARD_RING = 13 -- r≈13 jak Popiol/Mech/Sol

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), rp)
	return hit and hit.Position.Y or 158
end

function OchraCampService:Start()
	local Forest = ServiceRegistry.get("ForestService")
	if Forest then
		Forest:AddClearing(CENTER, RADIUS, RADIUS)
	else
		warn("[OchraCampService] brak ForestService — drzewa na obozie zostana")
	end

	local DummyService = ServiceRegistry.get("DummyService")
	local guards = 0
	if DummyService then
		local focus = Vector3.new(ALTAR_X, terrainY(ALTAR_X, ALTAR_Z) + 2.6, ALTAR_Z)
		-- 5 strazy: jedna Glowa (rodu/szaman), trzy Rytual, jeden Czlonek — tak jak
		-- Popiol/Mech, zeby fotografowanie roznych wypelnialo rozne karty dziennika.
		local CARDS = { "Glowa", "Rytual", "Rytual", "Rytual", "Czlonek" }
		for i = 1, 5 do
			local a = math.rad((i - 1) * 72)
			local px, pz = ALTAR_X + math.cos(a) * GUARD_RING, ALTAR_Z + math.sin(a) * GUARD_RING
			local py = terrainY(px, pz) + 2.6
			DummyService:SpawnCannibal("Ochra", CFrame.lookAt(Vector3.new(px, py, pz), focus), CARDS[i])
			guards += 1
		end
	else
		warn("[OchraCampService] brak DummyService — straz Ochry nie stanie")
	end

	print(string.format(
		"[OchraCampService] polana lasu r=%d @ (%d,%d) | straz %d (Ochra)",
		RADIUS, CENTER.X, CENTER.Z, guards
	))
end

return OchraCampService
