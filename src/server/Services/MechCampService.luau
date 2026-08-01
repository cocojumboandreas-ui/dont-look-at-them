--!strict
-- MechCampService — lekki serwis dla STATYCZNEGO obozu Mech (Pierwsi) @ (-1650,1600),
-- rog NW: niski omszaly warren (LeafyGrass) + luki korzeni nad tunelami + nory-kopuly +
-- swiecace grzyby + strumien + totem. Serwis NIE buduje geometrii — polana + straz.

local Workspace = game:GetService("Workspace")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local MechCampService = ServiceRegistry.register({ Name = "MechCampService" })

local FAMILY = "Mech"
local CAMP_X, CAMP_Z = -1650, 1600
local CLEAR_R = 300

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), rp)
	return hit and hit.Position.Y or 45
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

function MechCampService:Start()
	local center = Vector3.new(CAMP_X, terrainY(CAMP_X, CAMP_Z), CAMP_Z)

	local Forest = ServiceRegistry.get("ForestService")
	if Forest then
		Forest:AddClearing(center, CLEAR_R, CLEAR_R - 15)
	end
	local trees = clearTag("Forest_Tree", center, CLEAR_R)
	local ferns = clearTag("Forest_Fern", center, CLEAR_R - 15)

	-- Mech = najmniej liczni, prawie niewidzialni. Maly oddzial wokol totemu.
	local DummyService = ServiceRegistry.get("DummyService")
	local guards = 0
	if DummyService then
		local totem = Vector3.new(center.X, center.Y, center.Z + 8)
		local ty = terrainY(totem.X, totem.Z)
		local focus = Vector3.new(totem.X, ty + 2.6, totem.Z)
		local CARDS = { "Glowa", "Rytual", "Czlonek", "Rytual" }
		for i = 1, 4 do
			local a = math.rad(45 + (i - 1) * 90)
			local px, pz = totem.X + math.cos(a) * 11, totem.Z + math.sin(a) * 11
			local py = terrainY(px, pz) + 2.6
			DummyService:SpawnCannibal(FAMILY, CFrame.lookAt(Vector3.new(px, py, pz), focus), CARDS[i])
			guards += 1
		end
	end

	print(string.format(
		"[MechCampService] polana r=%d (-%d Forest_Tree/-%d Forest_Fern) @ (%d,%d) | straz %d (Mech)",
		CLEAR_R, trees, ferns, CAMP_X, CAMP_Z, guards
	))
end

return MechCampService
