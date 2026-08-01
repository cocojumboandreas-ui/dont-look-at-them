--!strict
-- DummyService — places ONE stationary R15-style cannibal on the path to Popiol.
-- No AI, no walking. It can turn its head (Neck) and torso (Waist); GazeService
-- drives those joints. Anchored HRP holds the rig rigid; joints pose the rest.

local Workspace = game:GetService("Workspace")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local PigmentConfig = require(ReplicatedStorage.Shared.Content.PigmentConfig)

local DummyService = ServiceRegistry.register({ Name = "DummyService" })

-- torso + head wear the family's colour; limbs stay skin. A family-painted PLAYER
-- looks the same — that's the point: you can't tell friend from cannibal by colour.
local FAMILY_COLOR: { [string]: Color3 } = {
	Ochra = PigmentConfig.COLOR_OCHRA,
	Popiol = PigmentConfig.COLOR_POPIOL,
	Sol = PigmentConfig.COLOR_SOL,
	Mech = PigmentConfig.COLOR_MECH,
}

-- Which family this cannibal belongs to. Its position comes from the tagged
-- Lair_Entrance marker (picked by name) — NO hardcoded coordinates.
local FAMILY = "Popiol"
local FACING_YAW = -math.pi / 2 -- orientation only; position is the marker's

local function groundYAt(x: number, z: number): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { Workspace.Terrain }
	params.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 300, z), Vector3.new(0, -600, 0), params)
	return hit and hit.Position.Y or 44
end

local function newPart(name: string, size: Vector3, color: Color3, parent: Instance): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.Anchored = false
	p.CanCollide = false
	p.Massless = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function motor(name: string, p0: BasePart, p1: BasePart, parent: Instance): Motor6D
	local m = Instance.new("Motor6D")
	m.Name = name
	m.Part0 = p0
	m.Part1 = p1
	m.C0 = p0.CFrame:Inverse() * p1.CFrame
	m.C1 = CFrame.identity
	m.Parent = parent
	return m
end

local function weld(a: BasePart, b: BasePart)
	local w = Instance.new("WeldConstraint")
	w.Part0 = a
	w.Part1 = b
	w.Parent = a
end

local function build(cf: CFrame, family: string, cardType: string?): Model
	local model = Instance.new("Model")
	model.Name = "Cannibal"

	local skin = PigmentConfig.COLOR_SKIN
	local famCol = FAMILY_COLOR[family] or skin -- torso + head = family colour

	local hrp = newPart("HumanoidRootPart", Vector3.new(2, 2, 1), skin, model)
	hrp.Transparency = 1
	hrp.Anchored = false -- walkable: the Humanoid moves it during a STAGE_4 chase
	hrp.Massless = false
	hrp.CFrame = cf

	local lower = newPart("LowerTorso", Vector3.new(2, 0.9, 1), famCol, model)
	lower.CFrame = cf * CFrame.new(0, -0.05, 0)
	local upper = newPart("UpperTorso", Vector3.new(2, 1.3, 1), famCol, model)
	upper.CFrame = cf * CFrame.new(0, 1.0, 0)
	local head = newPart("Head", Vector3.new(1.3, 1.3, 1.3), famCol, model)
	head.CFrame = cf * CFrame.new(0, 2.3, 0)

	local lArm = newPart("LeftUpperArm", Vector3.new(0.9, 1.9, 0.9), skin, model)
	lArm.CFrame = upper.CFrame * CFrame.new(-1.45, -0.2, 0)
	local rArm = newPart("RightUpperArm", Vector3.new(0.9, 1.9, 0.9), skin, model)
	rArm.CFrame = upper.CFrame * CFrame.new(1.45, -0.2, 0)
	local lLeg = newPart("LeftUpperLeg", Vector3.new(0.9, 1.9, 0.9), skin, model)
	lLeg.CFrame = lower.CFrame * CFrame.new(-0.5, -1.35, 0)
	local rLeg = newPart("RightUpperLeg", Vector3.new(0.9, 1.9, 0.9), skin, model)
	rLeg.CFrame = lower.CFrame * CFrame.new(0.5, -1.35, 0)

	-- collidable base so the walking Humanoid stands on terrain
	lower.CanCollide = true
	lLeg.CanCollide = true
	rLeg.CanCollide = true

	local hum = Instance.new("Humanoid")
	hum.RigType = Enum.HumanoidRigType.R15
	hum.EvaluateStateMachine = true
	hum.AutoRotate = true
	hum.WalkSpeed = 14 -- a hair under the player's 16: escapable, not free
	hum.HipHeight = 2.3
	-- NO floating name/health over the head — a "Cannibal" tag would give the whole
	-- game away, and names appear only on gaze (PlayerTagService), never by default.
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.Parent = model

	model.PrimaryPart = hrp

	-- joints (parented to HRP for easy, stable lookup by GazeService)
	motor("Root", hrp, lower, hrp)
	motor("Waist", lower, upper, hrp)
	motor("Neck", upper, head, hrp)

	-- static limbs
	weld(upper, lArm)
	weld(upper, rArm)
	weld(lower, lLeg)
	weld(lower, rLeg)

	model:SetAttribute("Family", family)
	-- Which journal card this subject yields when photographed. Absent -> CameraService
	-- falls back to JournalConfig.DEFAULT_TYPE ("Czlonek").
	if cardType then
		model:SetAttribute("CardType", cardType)
	end
	model:SetAttribute("HomeCF", cf) -- intended spawn pose (facing), before physics settle
	CollectionService:AddTag(model, "Cannibal")
	model.Parent = Workspace
	return model
end

-- Spawn a cannibal of a family at a CFrame. Reusable (lair + TEMP poligon).
-- cardType (optional): the journal card this subject yields — "Czlonek" (default),
-- "Rytual", "Glowa", ... A camp mixes types so one lair fills several journal slots.
function DummyService:SpawnCannibal(family: string, cf: CFrame, cardType: string?): Model
	return build(cf, family, cardType)
end

-- No auto-spawn: DummyService is now just the reusable rig builder. CampService
-- (and, temporarily, tests) drive spawning via SpawnCannibal. Kept groundYAt/
-- FAMILY/FACING_YAW off the hot path — callers pass their own CFrame.

return DummyService
