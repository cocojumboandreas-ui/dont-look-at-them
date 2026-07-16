--!strict
-- PopiolCampService — the real Popiol camp, built from the kit at runtime. Cannibals
-- circle a burning pyre with the idol standing in the flames, facing INWARD: from
-- outside you shoot their backs (counts); to catch the ritual you step among them.

local Workspace = game:GetService("Workspace")
local ServerStorage = game:GetService("ServerStorage")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local PopiolCampService = ServiceRegistry.register({ Name = "PopiolCampService" })

local FIRE_SOUND = "rbxassetid://134868242817030" -- Fire_CampfireLoop2, ~3.75s loop
-- (a 1.00s loop retriggered like gunfire; the "1-3 s" budget was for FOOTSTEPS)
local FAMILY = "Popiol"

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), rp)
	return hit and hit.Position.Y or 36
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

-- scatter clones of a template around the center; returns how many placed
local function scatter(opts): number
	local template = opts.template
	if not template then
		return 0
	end
	local placed = 0
	for _ = 1, opts.count do
		local rr = math.random()
		if opts.innerBias then
			rr = rr * rr -- denser toward rMin
		end
		local r = opts.rMin + (opts.rMax - opts.rMin) * rr
		local a = math.random() * math.pi * 2
		local x, z = opts.center.X + math.cos(a) * r, opts.center.Z + math.sin(a) * r
		if (x - opts.center.X) ^ 2 + (z - opts.center.Z) ^ 2 >= opts.keepClear ^ 2 then
			local clone = template:Clone()
			local scale = 0.9 + math.random() * 0.25 -- 0.9 .. 1.15
			clone.Size = template.Size * scale
			local y = terrainY(x, z) + clone.Size.Y * 0.5 - 0.3 -- bbox bottom on terrain
			local base = Vector3.new(x, y, z)
			if opts.faceCenter then
				clone.CFrame = CFrame.lookAt(base, Vector3.new(opts.center.X, y, opts.center.Z))
			else
				clone.CFrame = CFrame.new(base) * CFrame.Angles(0, math.random() * math.pi * 2, 0)
			end
			clone.Anchored = true
			CollectionService:AddTag(clone, opts.tag)
			clone.Parent = opts.folder
			placed += 1
		end
	end
	return placed
end

function PopiolCampService:Start()
	local MarkerService = ServiceRegistry.get("MarkerService")
	local DummyService = ServiceRegistry.get("DummyService")
	local T = ServerStorage:FindFirstChild("PopiolTemplates")
	if not T then
		warn("[PopiolCampService] brak ServerStorage/PopiolTemplates — wgraj kit")
		return
	end

	local lair = MarkerService:GetOne("Lair_Entrance_Popiol_02")
	if not lair then
		warn("[PopiolCampService] brak Lair_Entrance_Popiol_02")
		return
	end
	local gy = terrainY(lair.Position.X, lair.Position.Z)
	local center = Vector3.new(lair.Position.X, gy, lair.Position.Z)

	-- 4a: clearing
	local trees = clearTag("Forest_Tree", center, 55)
	local ferns = clearTag("Forest_Fern", center, 45)

	local folder = Instance.new("Folder")
	folder.Name = "CampPopiol"
	folder.Parent = Workspace

	-- 4e: scorched ground (Grass -> Asphalt) in a box around the camp
	local groundMat = Enum.Material.Asphalt
	pcall(function()
		local reg = Region3.new(
			Vector3.new(center.X - 60, gy - 20, center.Z - 60),
			Vector3.new(center.X + 60, gy + 30, center.Z + 60)
		):ExpandToGrid(4)
		Workspace.Terrain:ReplaceMaterial(reg, 4, Enum.Material.Grass, groundMat)
	end)

	-- 4b: pyre + idol in the flames
	local pyre = T:FindFirstChild("Pyre_01"):Clone()
	pyre.Anchored = true
	pyre.CFrame = CFrame.new(center.X, gy + pyre.Size.Y * 0.5 - 0.3, center.Z)
	pyre.Parent = folder
	CollectionService:AddTag(pyre, "Popiol_Pyre")

	local idol = T:FindFirstChild("Idol_Popiol"):Clone()
	idol.Anchored = true
	idol.CanCollide = false
	idol.CFrame = CFrame.new(center.X, gy + 4, center.Z) -- origin ~4 above base, IN the flames
	idol.Parent = folder
	CollectionService:AddTag(idol, "Popiol_Idol")

	local fire = Instance.new("Fire")
	fire.Size = 18
	fire.Heat = 12
	fire.Parent = pyre
	local light = Instance.new("PointLight")
	light.Range = 40
	light.Brightness = 2.5
	light.Color = Color3.fromRGB(255, 140, 40)
	light.Parent = pyre
	local sound = Instance.new("Sound")
	sound.SoundId = FIRE_SOUND
	sound.Looped = true
	sound.Volume = 0.6
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMaxDistance = 45
	sound.Parent = pyre
	sound:Play()
	CollectionService:AddTag(pyre, "RitualFire")

	-- 4c: 5 cannibals in a circle facing the fire
	for i = 1, 5 do
		local a = math.rad((i - 1) * 72)
		local px, pz = center.X + math.cos(a) * 12, center.Z + math.sin(a) * 12
		local py = terrainY(px, pz) + 2.6
		DummyService:SpawnCannibal(FAMILY, CFrame.lookAt(Vector3.new(px, py, pz), Vector3.new(center.X, py, center.Z)))
	end

	-- 4d: equipment (nothing within 8 studs of the pyre)
	local sp = { T:FindFirstChild("SkullPole_01"), T:FindFirstChild("SkullPole_02") }
	local spikes = { T:FindFirstChild("Spike_01"), T:FindFirstChild("Spike_02") }
	local huts = { T:FindFirstChild("Hut_Popiol_01"), T:FindFirstChild("Hut_Popiol_02") }

	local nSkull = 0
	for i = 1, 40 do
		nSkull += scatter({ template = sp[(i % 2) + 1], count = 1, folder = folder, center = center, rMin = 18, rMax = 50, innerBias = true, keepClear = 8, tag = "Popiol_SkullPole" })
	end
	local nSpike = 0
	-- gradient: only a THIN scattering near the fire (r 8..25 ~15), the dense palisade
	-- sits at the rim (r 25..55 ~105) — otherwise the cannibals drown in 120 even spikes.
	for i = 1, 15 do
		nSpike += scatter({ template = spikes[(i % 2) + 1], count = 1, folder = folder, center = center, rMin = 8, rMax = 25, keepClear = 8, tag = "Popiol_Spike" })
	end
	for i = 1, 105 do
		nSpike += scatter({ template = spikes[(i % 2) + 1], count = 1, folder = folder, center = center, rMin = 25, rMax = 55, keepClear = 8, tag = "Popiol_Spike" })
	end
	local nScaf = scatter({ template = T:FindFirstChild("Scaffold_01"), count = 8, folder = folder, center = center, rMin = 25, rMax = 45, keepClear = 8, tag = "Popiol_Scaffold" })
	local nBones = scatter({ template = T:FindFirstChild("Bones_01"), count = 25, folder = folder, center = center, rMin = 8, rMax = 25, keepClear = 8, tag = "Popiol_Bones" })
	local nHut = 0
	for i = 1, 10 do
		nHut += scatter({ template = huts[(i % 2) + 1], count = 1, folder = folder, center = center, rMin = 30, rMax = 50, keepClear = 8, faceCenter = true, tag = "Popiol_Hut" })
	end

	-- braziers with their own light
	local braz = T:FindFirstChild("Brazier_01")
	local nBraz = 0
	for _ = 1, 14 do
		local r = 20 + math.random() * 25
		local a = math.random() * math.pi * 2
		local x, z = center.X + math.cos(a) * r, center.Z + math.sin(a) * r
		local clone = braz:Clone()
		local scale = 0.9 + math.random() * 0.25
		clone.Size = braz.Size * scale
		clone.CFrame = CFrame.new(x, terrainY(x, z) + clone.Size.Y * 0.5 - 0.3, z) * CFrame.Angles(0, math.random() * math.pi * 2, 0)
		clone.Anchored = true
		CollectionService:AddTag(clone, "Popiol_Brazier")
		local bl = Instance.new("PointLight")
		bl.Range = 14
		bl.Brightness = 0.8
		bl.Color = Color3.fromRGB(255, 140, 40)
		bl.Parent = clone
		clone.Parent = folder
		nBraz += 1
	end

	print(string.format(
		"[PopiolCampService] polana -%d Forest_Tree/-%d Forest_Fern | pyre+idol+ogien | 5 kanibali | SkullPole %d, Spike %d, Scaffold %d, Bones %d, Hut %d, Brazier %d",
		trees, ferns, nSkull, nSpike, nScaf, nBones, nHut, nBraz
	))
end

return PopiolCampService
