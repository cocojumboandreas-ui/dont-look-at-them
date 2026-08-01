--!strict
-- SolCampService — lekki serwis dla RECZNIE zbudowanego obozu Soli (statyczny
-- `Workspace.Sol_Camp` na krancu mapy @ (-1684,1684), zbudowany z kitu Sol przez
-- execute_luau: platforma z terenu Salt + iglice + namiot + oltarz + nisze-mumie).
-- Serwis NIE buduje geometrii (jest juz w placu) — tylko:
--   1) rejestruje POLANE w lesie-danych (klient + proxy pomijaja drzewa na platformie),
--   2) stawia MALY oddzial strazy (Sol = najmniej liczni, najbardziej czujni),
-- wzorzec jak OchraCampService/PopiolCampService. Kontrast do oblej Ochry.

local Workspace = game:GetService("Workspace")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local SolCampService = ServiceRegistry.register({ Name = "SolCampService" })

local FAMILY = "Sol"
-- Srodek obozu = staly marker platformy Soli (zbudowanej na krancu mapy).
local CAMP_X, CAMP_Z = 1700, 1500
local CLEAR_R = 300 -- platforma ma r~285; z zapasem

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), rp)
	return hit and hit.Position.Y or 58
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

function SolCampService:Start()
	local center = Vector3.new(CAMP_X, terrainY(CAMP_X, CAMP_Z), CAMP_Z)

	-- 1) polana: dziura w lesie-danych na calej platformie (klient pomija te drzewa,
	--    ForestService proxy tez). clearTag domiata ewentualne instancje.
	local Forest = ServiceRegistry.get("ForestService")
	if Forest then
		Forest:AddClearing(center, CLEAR_R, CLEAR_R - 15)
	end
	local trees = clearTag("Forest_Tree", center, CLEAR_R)
	local ferns = clearTag("Forest_Fern", center, CLEAR_R - 15)

	-- 2) MALY oddzial strazy wokol oltarza (Sol = najmniej liczni). Oltarz stoi
	--    przed namiotem @ ~(cx, cz-26). Karty: matriarchini (Glowa) + Rytual + Czlonek.
	local DummyService = ServiceRegistry.get("DummyService")
	local guards = 0
	if DummyService then
		local altar = Vector3.new(center.X, center.Y, center.Z - 14)
		local ay = terrainY(altar.X, altar.Z)
		local focus = Vector3.new(altar.X, ay + 2.6, altar.Z)
		local CARDS = { "Glowa", "Rytual", "Czlonek" }
		for i = 1, 3 do
			local a = math.rad(90 + (i - 1) * 120) -- 90/210/330 wokol oltarza
			local px, pz = altar.X + math.cos(a) * 9, altar.Z + math.sin(a) * 9
			local py = terrainY(px, pz) + 2.6
			DummyService:SpawnCannibal(
				FAMILY,
				CFrame.lookAt(Vector3.new(px, py, pz), focus), -- twarza do oltarza (plecy na zewnatrz)
				CARDS[i]
			)
			guards += 1
		end
	end

	print(string.format(
		"[SolCampService] polana r=%d (-%d Forest_Tree/-%d Forest_Fern) @ (%d,%d) | straz %d (Sol)",
		CLEAR_R, trees, ferns, CAMP_X, CAMP_Z, guards
	))
end

return SolCampService
