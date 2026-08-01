--!strict
-- PopiolCampService — lekki serwis dla STATYCZNEGO obozu Popiolu (Workspace.Popiol_Camp
-- @ (1550,-1500), na skraju wyspy, zbudowany z kitu przez execute_luau: bazaltowy kopiec
-- + pyre + spalony las martwych drzew + tipi + palisada z kolcow + brama z bali + schody).
-- Serwis NIE buduje geometrii (jest juz w placu) — tylko:
--   1) rejestruje POLANE w lesie-danych (klient + proxy pomijaja drzewa na platformie),
--   2) stawia oddzial strazy wokol pyre (Popiol = ceremonialni, zawsze przy ogniu).
-- (Wczesniej budowal caly oboz w runtime z PopiolTemplates — zastapione statycznym kitem.)

local Workspace = game:GetService("Workspace")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local PopiolCampService = ServiceRegistry.register({ Name = "PopiolCampService" })

local FAMILY = "Popiol"
local CAMP_X, CAMP_Z = 1800, -1800
local CLEAR_R = 300

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 420, z), Vector3.new(0, -840, 0), rp)
	return hit and hit.Position.Y or 44
end

local function clearTag(tag: string, center: Vector3, radius: number): number
	local removed, r2 = 0, radius * radius
	for _, p in ipairs(CollectionService:GetTagged(tag)) do
		if p:IsA("BasePart") then
			local dx, dz = p.Position.X - center.X, p.Position.Z - center.Z
			if dx * dx + dz * dz <= r2 then
				p:Destroy()
				removed += 1
			end
		end
	end
	return removed
end

function PopiolCampService:Start()
	local center = Vector3.new(CAMP_X, terrainY(CAMP_X, CAMP_Z), CAMP_Z)

	local Forest = ServiceRegistry.get("ForestService")
	if Forest then
		Forest:AddClearing(center, CLEAR_R, CLEAR_R - 15)
	end
	local trees = clearTag("Forest_Tree", center, CLEAR_R)
	local ferns = clearTag("Forest_Fern", center, CLEAR_R - 15)

	-- 5 kanibali w kregu wokol pyre (dais), twarza do ognia. Mix kart: szaman (Glowa),
	-- rytual x3, czlonek — jeden oboz wypelnia trzy sloty dziennika.
	local DummyService = ServiceRegistry.get("DummyService")
	local guards = 0
	if DummyService then
		local dy = terrainY(center.X, center.Z)
		local focus = Vector3.new(center.X, dy + 2.6, center.Z)
		local CARDS = { "Glowa", "Rytual", "Rytual", "Rytual", "Czlonek" }
		for i = 1, 5 do
			local a = math.rad((i - 1) * 72)
			local px, pz = center.X + math.cos(a) * 13, center.Z + math.sin(a) * 13
			local py = terrainY(px, pz) + 2.6
			DummyService:SpawnCannibal(FAMILY, CFrame.lookAt(Vector3.new(px, py, pz), focus), CARDS[i])
			guards += 1
		end
	end

	print(string.format(
		"[PopiolCampService] polana r=%d (-%d Forest_Tree/-%d Forest_Fern) @ (%d,%d) | straz %d (Popiol)",
		CLEAR_R, trees, ferns, CAMP_X, CAMP_Z, guards
	))
end

return PopiolCampService
