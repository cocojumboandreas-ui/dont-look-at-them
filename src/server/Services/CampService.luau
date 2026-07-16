--!strict
-- CampService — the Popiol camp: the payoff for reaching the smoke. Cannibals
-- circle a ritual fire facing INWARD, so from outside you shoot their backs (counts)
-- but to catch the ritual you must step among them (some now facing you). Built at
-- runtime from markers; the place still carries only terrain + forest.

local Workspace = game:GetService("Workspace")
local ServerStorage = game:GetService("ServerStorage")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local PigmentConfig = require(ReplicatedStorage.Shared.Content.PigmentConfig)

local CampService = ServiceRegistry.register({ Name = "CampService" })

local FIRE_SOUND = "rbxassetid://134868242817030" -- Fire_CampfireLoop2, 3.75s loop
local FAMILY = "Popiol"

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), rp)
	return hit and hit.Position.Y or 36
end

-- destroy tagged parts within a horizontal radius; returns how many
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

function CampService:Start()
	local MarkerService = ServiceRegistry.get("MarkerService")
	local DummyService = ServiceRegistry.get("DummyService")

	local lair = MarkerService:GetOne("Lair_Entrance_Popiol_02")
	if not lair then
		warn("[CampService] brak Lair_Entrance_Popiol_02 — nie stawiam obozu")
		return
	end
	local center = Vector3.new(lair.Position.X, terrainY(lair.Position.X, lair.Position.Z), lair.Position.Z)

	-- B1: clearing (readable camp + room for the cannibals to walk)
	local trees = clearTag("Forest_Tree", center, 55)
	local ferns = clearTag("Forest_Fern", center, 45)

	-- container; Persistent so the fire + smoke have a chance from the beach
	local camp = Instance.new("Model")
	camp.Name = "PopiolCamp"
	camp.Parent = Workspace

	local templates = ServerStorage:FindFirstChild("ForestTemplates")
	local logTemplate = templates and templates:FindFirstChild("Log_01")
	local rockTemplate = templates and templates:FindFirstChild("Rock_01")

	-- B2: ritual fire — logs in a cone + Fire + light + crackle
	if logTemplate then
		for i = 1, 5 do
			local log = logTemplate:Clone()
			log.Anchored = true
			log.CanCollide = false
			log.CFrame = CFrame.new(center + Vector3.new(0, 0.4, 0))
				* CFrame.Angles(0, math.rad(i * 72), 0)
				* CFrame.new(0, 0, -1.3)
				* CFrame.Angles(math.rad(62), 0, 0)
			log.Parent = camp
		end
	end
	local fireBase = Instance.new("Part")
	fireBase.Name = "RitualFire"
	fireBase.Size = Vector3.new(3, 1, 3)
	fireBase.Anchored = true
	fireBase.CanCollide = false
	fireBase.Transparency = 1
	fireBase.Position = center + Vector3.new(0, 1.2, 0)
	fireBase.Parent = camp
	camp.PrimaryPart = fireBase

	local fire = Instance.new("Fire")
	fire.Size = 8
	fire.Heat = 8
	fire.Parent = fireBase
	local light = Instance.new("PointLight")
	light.Range = 35
	light.Brightness = 2
	light.Color = Color3.fromRGB(255, 140, 40)
	light.Parent = fireBase
	local sound = Instance.new("Sound")
	sound.SoundId = FIRE_SOUND
	sound.Looped = true
	sound.Volume = 0.6
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMaxDistance = 45
	sound.Parent = fireBase
	sound:Play()
	CollectionService:AddTag(fireBase, "RitualFire")

	-- B5: smoke as a particle (rectangle is gone). Persistent camp gives it the
	-- best shot at long range; whether it survives streaming is tested + reported.
	local smoke = Instance.new("ParticleEmitter")
	smoke.Texture = "rbxasset://textures/particles/smoke_main.dds"
	smoke.Color = ColorSequence.new(Color3.fromRGB(58, 56, 54))
	smoke.Transparency = NumberSequence.new(0.8)
	smoke.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 10),
		NumberSequenceKeypoint.new(1, 45),
	})
	smoke.Lifetime = NumberRange.new(6, 9)
	smoke.Rate = 7
	smoke.Speed = NumberRange.new(12, 18)
	smoke.SpreadAngle = Vector2.new(6, 6)
	smoke.Acceleration = Vector3.new(0, 3, 0)
	smoke.LightEmission = 0
	smoke.Parent = fireBase

	pcall(function()
		camp.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	end)

	-- B3: 5 cannibals on a circle r=12, each facing the fire
	for i = 1, 5 do
		local a = math.rad((i - 1) * 72)
		local px = center.X + math.cos(a) * 12
		local pz = center.Z + math.sin(a) * 12
		local py = terrainY(px, pz) + 2.6
		local cf = CFrame.lookAt(Vector3.new(px, py, pz), Vector3.new(center.X, py, center.Z))
		DummyService:SpawnCannibal(FAMILY, cf)
	end

	-- B4: make the pigment pit findable (small clearing + decor + a soft glow)
	local pitTrees = 0
	local pit = MarkerService:GetOne("PigmentPit_Popiol_02")
	if pit then
		local pc = Vector3.new(pit.Position.X, terrainY(pit.Position.X, pit.Position.Z), pit.Position.Z)
		pitTrees = clearTag("Forest_Tree", pc, 18)
		if rockTemplate then
			for i = 1, 4 do
				local a = math.rad(i * 90 + 45)
				local rock = rockTemplate:Clone()
				rock.Anchored = true
				rock.CanCollide = false
				local rx, rz = pc.X + math.cos(a) * 4.5, pc.Z + math.sin(a) * 4.5
				rock.CFrame = CFrame.new(rx, terrainY(rx, rz) + 0.3, rz)
				rock.Parent = camp
			end
		end
		local glow = Instance.new("Part")
		glow.Name = "PitGlow"
		glow.Size = Vector3.new(1, 1, 1)
		glow.Anchored = true
		glow.CanCollide = false
		glow.Transparency = 1
		glow.Position = pc + Vector3.new(0, 3, 0)
		glow.Parent = camp
		local pl = Instance.new("PointLight")
		pl.Range = 20
		pl.Brightness = 0.8
		pl.Color = PigmentConfig.COLOR_POPIOL
		pl.Parent = glow
	end

	print(string.format(
		"[CampService] polana: -%d Forest_Tree (55r), -%d Forest_Fern (45r) | misa: -%d Forest_Tree (18r) | 5 kanibali, ognisko+dym",
		trees, ferns, pitTrees
	))
end

return CampService
