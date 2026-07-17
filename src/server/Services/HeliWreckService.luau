--!strict
-- HeliWreckService — the real crashed helicopter at the beach spawn. Replaces the
-- placeholder box that SessionService used to build. This is second 0:00: you wake
-- up BESIDE it and it STILL smokes. It didn't fall out of the sky — it came in low
-- off the sea (-Z), landed and was DRAGGED: a scorched trail runs back toward the
-- water, the nose plowed into the sand pointing inland. The bank prompt lives here
-- now, wired to SessionService:Bank (kept from the placeholder).

local Workspace = game:GetService("Workspace")
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local HeliWreckService = ServiceRegistry.register({ Name = "HeliWreckService" })

-- crash pose. Hull mesh length is local +X (~41 studs); sea is toward -Z.
local YAW = -math.pi / 2 -- rotate hull length -> world Z, nose (+X) points inland (+Z)
local PITCH = 0.12 -- nose digs down into the sand
local ROLL = 0.08 -- rolled onto one side
local TRAIL_LEN = 50 -- scorched drag trail behind the wreck, toward the sea (-Z)
local TRAIL_HALF_W = 5 -- ~10 studs wide

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 300, z), Vector3.new(0, -600, 0), rp)
	return hit and hit.Position.Y or 8
end

local function place(template: Instance, cf: CFrame, folder: Instance, collide: boolean): BasePart
	local p = template:Clone() :: BasePart
	p:PivotTo(cf)
	p.Anchored = true
	p.CanCollide = collide
	p.Parent = folder
	return p
end

function HeliWreckService:Start()
	local MarkerService = ServiceRegistry.get("MarkerService")
	local Session = ServiceRegistry.get("SessionService")
	local T = ServerStorage:FindFirstChild("HeliTemplates")
	if not T then
		warn("[HeliWreckService] brak ServerStorage/HeliTemplates — wgraj kit")
		return
	end
	local ex = MarkerService:GetOne("Extraction_01")
	if not ex then
		warn("[HeliWreckService] brak Extraction_01")
		return
	end

	-- clear placeholder / any earlier build
	local oldBox = Workspace:FindFirstChild("Wrak")
	if oldBox then
		oldBox:Destroy()
	end
	local oldF = Workspace:FindFirstChild("HeliWreck")
	if oldF then
		oldF:Destroy()
	end

	local wx, wz = ex.Position.X + 12, ex.Position.Z -- 12 studs off spawn (verified, unchanged)
	local gy = terrainY(wx, wz)
	local baseCF = CFrame.new(Vector3.new(wx, gy, wz))
		* CFrame.Angles(PITCH, YAW, ROLL)
		* CFrame.Angles(math.rad(90), 0, 0) -- upright fix: FBX meshes import lying on their back

	local folder = Instance.new("Folder")
	folder.Name = "HeliWreck"
	folder.Parent = Workspace

	-- 4a: assemble the airframe (all parts share origin -> same pivot CFrame)
	local COLLIDE = { Heli_Hull = true } -- hull is solid; the rest is thin/decorative
	local hull: BasePart? = nil
	for _, part in ipairs(T:GetChildren()) do
		if part:IsA("BasePart") and part.Name:match("^Heli_") then
			local pl = place(part, baseCF, folder, COLLIDE[part.Name] == true)
			if part.Name == "Heli_Hull" then
				hull = pl
			end
		end
	end

	-- 4b: the DRAG TRAIL — terrain, not geometry. It landed and slid; this scorched
	-- strip toward the sea (-Z) tells the whole story: it didn't drop, it was pulled.
	pcall(function()
		local reg = Region3.new(
			Vector3.new(wx - TRAIL_HALF_W, gy - 8, wz - TRAIL_LEN),
			Vector3.new(wx + TRAIL_HALF_W, gy + 4, wz + 6)
		):ExpandToGrid(4)
		Workspace.Terrain:ReplaceMaterial(reg, 4, Enum.Material.Sand, Enum.Material.Asphalt)
		Workspace.Terrain:ReplaceMaterial(reg, 4, Enum.Material.Grass, Enum.Material.Asphalt)
	end)

	-- 4c: smoke, sparks, a small fire + light at the engine head. It has to SMOKE.
	if hull then
		local head = Instance.new("Part")
		head.Name = "WreckHead"
		head.Size = Vector3.new(1, 1, 1)
		head.Transparency = 1
		head.Anchored = true
		head.CanCollide = false
		head.CFrame = CFrame.new((hull :: BasePart).Position + Vector3.new(0, 5, 0))
		head.Parent = folder

		local smoke = Instance.new("ParticleEmitter")
		smoke.Name = "Smoke"
		smoke.Color = ColorSequence.new(Color3.fromRGB(92, 92, 96))
		smoke.Transparency = NumberSequence.new(0.75)
		smoke.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 5),
			NumberSequenceKeypoint.new(1, 13),
		})
		smoke.Lifetime = NumberRange.new(3.0, 5.0)
		smoke.Rate = 14
		smoke.Speed = NumberRange.new(5, 9)
		smoke.SpreadAngle = Vector2.new(16, 16)
		smoke.Acceleration = Vector3.new(0, 6, 0) -- rises
		smoke.Rotation = NumberRange.new(0, 360)
		smoke.RotSpeed = NumberRange.new(-20, 20)
		smoke.Parent = head

		local sparks = Instance.new("ParticleEmitter")
		sparks.Name = "Sparks"
		sparks.Color = ColorSequence.new(Color3.fromRGB(255, 150, 40))
		sparks.Transparency = NumberSequence.new(0)
		sparks.Size = NumberSequence.new(0.15)
		sparks.Lifetime = NumberRange.new(0.3, 0.6) -- short
		sparks.Rate = 22
		sparks.Speed = NumberRange.new(8, 16) -- fast
		sparks.SpreadAngle = Vector2.new(45, 45)
		sparks.Acceleration = Vector3.new(0, -22, 0)
		sparks.LightEmission = 1
		sparks.Parent = head

		local fire = Instance.new("Fire")
		fire.Size = 6
		fire.Heat = 8
		fire.Parent = head

		local light = Instance.new("PointLight")
		light.Range = 20
		light.Brightness = 1.2
		light.Color = Color3.fromRGB(255, 140, 60)
		light.Parent = head
	end

	-- 4d: scattered equipment (r 8..25, seated on sand, random yaw). It burst out of
	-- the hold on impact — spread around, not in a row.
	local SCATTER = {
		{ name = "Crate_Samples", n = 2, collide = true },
		{ name = "Crate_FieldGear", n = 2, collide = true },
		{ name = "Case_Equip", n = 3, collide = true },
		{ name = "Panel_01", n = 3, collide = false },
		{ name = "Panel_02", n = 3, collide = false },
	}
	local nScatter = 0
	for _, spec in ipairs(SCATTER) do
		local tmpl = T:FindFirstChild(spec.name)
		if tmpl and tmpl:IsA("BasePart") then
			for _ = 1, spec.n do
				local a = math.random() * math.pi * 2
				local r = 8 + math.random() * 17
				local px, pz = wx + math.cos(a) * r, wz + math.sin(a) * r
				local py = terrainY(px, pz)
				local cf = CFrame.new(px, py, pz) * CFrame.Angles(0, math.random() * math.pi * 2, 0)
				place(tmpl, cf, folder, spec.collide)
				nScatter += 1
			end
		end
	end

	-- the bank prompt (kept from the placeholder): banks the photo buffer at the wreck
	if hull then
		local prompt = Instance.new("ProximityPrompt")
		prompt.ActionText = "Zapisz zdjecia"
		prompt.HoldDuration = 1.5
		prompt.MaxActivationDistance = 14 -- reaches the spawn ~12 studs away
		prompt.RequiresLineOfSight = false
		prompt.Parent = hull
		prompt.Triggered:Connect(function(player)
			Session:Bank(player)
		end)
	end

	print(string.format(
		"[HeliWreckService] wrak zlozony @(%.0f, %.1f, %.0f) | slad %d studs -Z | dym+iskry+ogien | sprzet rozsypany %d",
		wx, gy, wz, TRAIL_LEN, nScatter
	))
end

return HeliWreckService
