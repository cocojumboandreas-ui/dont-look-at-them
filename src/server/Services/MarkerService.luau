--!strict
-- MarkerService — builds Workspace/Markers AT RUNTIME from the git-tracked
-- markers.json (synced by Rojo as ReplicatedStorage.Shared.Content.markers).
-- The place file no longer carries markers — code + data, both in git.
--
-- Axis map: Roblox X = blender.x, Roblox Z = blender.y, Roblox Y = RAYCAST
-- (Blender is Z-up; Studio voxel terrain is quantized, so we seat on the actual
-- surface, not blender.z). Raycast excludes Forest + Markers and skips any
-- non-Terrain hit (e.g. the SpawnLocation pad overlapping Extraction).

local Workspace = game:GetService("Workspace")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local markersData = require(ReplicatedStorage.Shared.Content.markers)

local MarkerService = ServiceRegistry.register({ Name = "MarkerService" })
MarkerService._byTag = {} :: { [string]: { BasePart } }
MarkerService._byName = {} :: { [string]: BasePart }

-- Raycast down to Terrain, skipping any non-Terrain instance in the way.
local function castTerrain(rx: number, rz: number, ignore: { Instance }): (RaycastResult?, number)
	local localIgnore = table.clone(ignore)
	local skipped = 0
	for _ = 1, 8 do
		local rp = RaycastParams.new()
		rp.FilterType = Enum.RaycastFilterType.Exclude
		rp.FilterDescendantsInstances = localIgnore
		rp.IgnoreWater = true
		local hit = Workspace:Raycast(Vector3.new(rx, 400, rz), Vector3.new(0, -800, 0), rp)
		if not hit then
			return nil, skipped
		end
		if hit.Instance:IsA("Terrain") then
			return hit, skipped
		end
		skipped += 1
		table.insert(localIgnore, hit.Instance)
	end
	return nil, skipped
end

function MarkerService:Init()
	local old = Workspace:FindFirstChild("Markers")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Markers"
	folder.Parent = Workspace

	local ignore: { Instance } = { folder }
	local forest = Workspace:FindFirstChild("Forest")
	if forest then
		table.insert(ignore, forest)
	end

	local placed, skippedTotal, missed = 0, 0, 0
	for _, m in ipairs(markersData.markers) do
		local rx, rz = m.x, m.y -- Roblox X = blender.x, Roblox Z = blender.y
		local hit, skipped = castTerrain(rx, rz, ignore)
		skippedTotal += skipped
		if not hit then
			missed += 1
			warn(string.format("[MarkerService] %s: brak Terrain pod raycastem — pomijam", m.name))
		else
			local p = Instance.new("Part")
			p.Name = m.name
			p.Size = Vector3.new(2, 2, 2)
			p.Anchored = true
			p.CanCollide = false
			p.Transparency = 1
			p.Position = Vector3.new(rx, hit.Position.Y + 2, rz)
			p.Parent = folder
			CollectionService:AddTag(p, m.tag)
			self._byName[m.name] = p
			self._byTag[m.tag] = self._byTag[m.tag] or {}
			table.insert(self._byTag[m.tag], p)
			placed += 1
		end
	end
	print(string.format(
		"[MarkerService] postawiono %d/%d markerow (pominieto nie-Terrain: %d, MISS: %d)",
		placed, #markersData.markers, skippedTotal, missed
	))
end

function MarkerService:GetByTag(tag: string): { BasePart }
	return self._byTag[tag] or {}
end

function MarkerService:GetOne(name: string): BasePart?
	return self._byName[name]
end

return MarkerService
