--!strict
-- IntroService — the first 60 seconds, tuned to what EXISTS (no combat, no blood).
-- 1) a smoke pillar over Popiol's zone: the only navigation, visible from the beach.
-- 2) a dead researcher by the wreck whose journal states the rules.
-- No arrows, no minimap, no tooltips. Smoke says where; the journal says what.

local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local PigmentConfig = require(ReplicatedStorage.Shared.Content.PigmentConfig)

local IntroService = ServiceRegistry.register({ Name = "IntroService" })
IntroService._read = {} :: { [Player]: boolean }

local SKIN = PigmentConfig.COLOR_SKIN

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), rp)
	return hit and hit.Position.Y or 0
end

-- Smoke as GEOMETRY (particles/small parts do not stream in from 2300 studs) and
-- flagged Persistent so it survives streaming and is visible from the beach.
local function buildSmoke(marker: BasePart)
	local gy = terrainY(marker.Position.X, marker.Position.Z)
	local model = Instance.new("Model")
	model.Name = "SmokePopiol"
	local part = Instance.new("Part")
	part.Name = "Slup"
	part.Size = Vector3.new(60, 700, 60)
	part.Position = Vector3.new(marker.Position.X, gy + 350, marker.Position.Z) -- base on ground, 700 tall
	part.Color = Color3.fromRGB(40, 38, 36)
	part.Transparency = 0.75
	part.Material = Enum.Material.SmoothPlastic
	part.CanCollide = false
	part.CastShadow = false
	part.Anchored = true
	part.Parent = model
	model.PrimaryPart = part
	model.Parent = Workspace

	local ok = pcall(function()
		model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	end)
	if not ok then
		local function persist(p: Player)
			pcall(function()
				model:AddPersistentPlayer(p)
			end)
		end
		for _, p in ipairs(Players:GetPlayers()) do
			persist(p)
		end
		Players.PlayerAdded:Connect(persist)
	end
	return part, gy
end

local function newAnchored(name: string, size: Vector3, cframe: CFrame, parent: Instance): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cframe
	p.Color = SKIN
	p.Material = Enum.Material.SmoothPlastic
	p.Anchored = true
	p.CanCollide = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- Same proportions as the DummyService rig, laid on its back (no Humanoid).
local function buildCorpse(pos: Vector3): (Model, BasePart)
	local base = CFrame.new(pos) * CFrame.Angles(-math.pi / 2, 0, 0)
	local model = Instance.new("Model")
	model.Name = "ZmarlyBadacz"
	newAnchored("HumanoidRootPart", Vector3.new(2, 2, 1), base, model).Transparency = 1
	local lower = newAnchored("LowerTorso", Vector3.new(2, 0.9, 1), base * CFrame.new(0, -0.05, 0), model)
	local upper = newAnchored("UpperTorso", Vector3.new(2, 1.3, 1), base * CFrame.new(0, 1.0, 0), model)
	newAnchored("Head", Vector3.new(1.3, 1.3, 1.3), base * CFrame.new(0, 2.3, 0), model)
	newAnchored("LeftUpperArm", Vector3.new(0.9, 1.9, 0.9), upper.CFrame * CFrame.new(-1.45, -0.2, 0), model)
	newAnchored("RightUpperArm", Vector3.new(0.9, 1.9, 0.9), upper.CFrame * CFrame.new(1.45, -0.2, 0), model)
	newAnchored("LeftUpperLeg", Vector3.new(0.9, 1.9, 0.9), lower.CFrame * CFrame.new(-0.5, -1.35, 0), model)
	newAnchored("RightUpperLeg", Vector3.new(0.9, 1.9, 0.9), lower.CFrame * CFrame.new(0.5, -1.35, 0), model)
	model.Parent = Workspace
	return model, upper
end

function IntroService:Init()
	local remote = ReplicatedStorage:FindFirstChild("ReadJournal")
	if not remote then
		remote = Instance.new("RemoteEvent")
		remote.Name = "ReadJournal"
		remote.Parent = ReplicatedStorage
	end
	self._remote = remote
end

function IntroService:Start()
	local MarkerService = ServiceRegistry.get("MarkerService")

	-- 1. smoke over Popiol's zone
	local zone = MarkerService:GetOne("Zone_Popiol_02")
	if not zone then
		warn("[IntroService] brak Zone_Popiol_02 — nie stawiam dymu")
	else
		buildSmoke(zone)
		print("[IntroService] slup dymu nad Zone_Popiol_02")
	end

	-- 2. dead researcher beside the wreck (wreck sits 12 studs +X of Extraction)
	local ex = MarkerService:GetOne("Extraction_01")
	if not ex then
		warn("[IntroService] brak Extraction_01 — nie stawiam badacza")
	else
		local cx, cz = ex.Position.X + 12, ex.Position.Z - 6
		local corpse, torso = buildCorpse(Vector3.new(cx, terrainY(cx, cz) + 1.2, cz))
		local prompt = Instance.new("ProximityPrompt")
		prompt.ActionText = "Przeczytaj dziennik"
		prompt.HoldDuration = 0
		prompt.MaxActivationDistance = 8
		prompt.RequiresLineOfSight = false
		prompt.Parent = torso
		prompt.Triggered:Connect(function(player)
			if self._read[player] then
				return
			end
			self._read[player] = true
			self._remote:FireClient(player)
		end)
		print("[IntroService] zmarly badacz przy wraku")
	end

	Players.PlayerRemoving:Connect(function(player)
		self._read[player] = nil
	end)
end

return IntroService
