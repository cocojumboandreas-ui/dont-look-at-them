--!strict
-- ============================================================================
-- TEMP / TESTOWE — poligon przy plazy. USUN, gdy oboz Popiolu bedzie mial
-- zawartosc. Istnieje TYLKO po to, by iteracja trwala 15 s zamiast 3 min biegu.
-- ============================================================================

local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local TestGroundService = ServiceRegistry.register({ Name = "TestGroundService" })

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), rp)
	return hit and hit.Position.Y or 8
end

function TestGroundService:Start()
	local Pigment = ServiceRegistry.get("PigmentStationService")
	local Dummy = ServiceRegistry.get("DummyService")

	local spawn = Workspace:FindFirstChild("SpawnLocation")
	local base = spawn and spawn.Position or Vector3.new(40, 11, -1320)

	-- 150 studs toward +Z: a Popiol bowl (reuses the real station builder)
	local bx, bz = base.X, base.Z + 150
	Pigment:SpawnBowl("Popiol", Vector3.new(bx, terrainY(bx, bz), bz))

	-- 130 studs past the bowl: one cannibal — OUTSIDE GAZE_RANGE (80) with margin,
	-- so you can reach the clay unpainted without being spotted on the way.
	local dx, dz = base.X, bz + 130
	local dy = terrainY(dx, dz)
	Dummy:SpawnCannibal("Popiol", CFrame.new(dx, dy + 2.6, dz) * CFrame.Angles(0, -math.pi / 2, 0))

	print(string.format("[Poligon] misa + manekin (dystans misa<->manekin = %d studs)", math.floor((Vector2.new(bx, bz) - Vector2.new(dx, dz)).Magnitude + 0.5)))
end

return TestGroundService
