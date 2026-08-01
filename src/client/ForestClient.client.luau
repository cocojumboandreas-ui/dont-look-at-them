--!strict
-- ForestClient — the client half of the "light world" architecture. The forest is
-- DATA (ReplicatedStorage.ForestData); THIS script turns only the player's
-- surroundings into instances, sized to the device tier, and adapts the tier to
-- the measured FPS. A weak phone renders ~200 trees in fog; a PC renders ~1600.
--
-- Separate LocalScript on purpose: if the main Client script ever errors, the
-- world still renders (and vice versa). No remotes needed — data ships in the place.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local UserInputService = game:GetService("UserInputService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PerfConfig = require(ReplicatedStorage.Shared.Content.PerfConfig)
local ForestData = require(ReplicatedStorage.ForestData.index)

local player = Players.LocalPlayer
local CHUNK = ForestData.CHUNK
local STRIDE = ForestData.STRIDE

-- ============================ templates ============================
-- Pre-processed clones: zero physics/query cost. Collision toggles per zone later.
local FERN_ID = table.find(ForestData.TYPES, "Fern_01")
local templates: { BasePart } = {}
do
	local kit = ReplicatedStorage.Assets.Kit
	for i, name in ForestData.TYPES do
		local t = (kit:FindFirstChild(name) :: BasePart):Clone()
		t.Anchored = true
		t.CanCollide = false
		t.CanQuery = false
		t.CanTouch = false
		t.CastShadow = false
		t.Massless = true
		templates[i] = t
	end
end

-- ============================ tier ============================
local tierName = "HIGH"
if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then
	tierName = "LOW" -- phone/tablet: start safe, adaptation can climb
elseif UserInputService.GamepadEnabled and not UserInputService.KeyboardEnabled then
	tierName = "MID" -- console
end
local tier: PerfConfig.Tier = PerfConfig.tiers[tierName]

local function applyTier()
	tier = PerfConfig.tiers[tierName]
	Lighting.FogStart = tier.fogStart
	Lighting.FogEnd = tier.fogEnd
	Lighting.GlobalShadows = tier.shadows
	pcall(function()
		workspace.Terrain.Decoration = tier.terrainDecoration -- local only; grass is a big mobile cost
	end)
	print("[ForestClient] tier: " .. tierName)
end

-- ============================ clearings ============================
-- Camps clear forest circles. The server (ForestService) publishes them as a JSON
-- attribute on the ForestData folder; trees inside are skipped at chunk build.
local clearings: { { x: number, z: number, r: number, rFern: number } } = {}
local clearingsVersion = 0

local function readClearings()
	local raw = ReplicatedStorage.ForestData:GetAttribute("Clearings")
	if type(raw) == "string" and #raw > 0 then
		local ok, list = pcall(HttpService.JSONDecode, HttpService, raw)
		if ok then
			clearings = list
			clearingsVersion += 1
		end
	end
end

local function inClearing(x: number, z: number, isFern: boolean): boolean
	for _, c in clearings do
		local r = isFern and c.rFern or c.r
		local dx, dz = x - c.x, z - c.z
		if dx * dx + dz * dz < r * r then
			return true
		end
	end
	return false
end

-- ============================ chunk renderer ============================
local root = Instance.new("Folder")
root.Name = "ClientForest"
root.Parent = workspace

type LoadedChunk = { model: Model, collidable: { BasePart }, colliding: boolean, version: number }
local loaded: { [string]: LoadedChunk } = {}
local buildQueue: { string } = {}
local queued: { [string]: boolean } = {}

local function buildChunk(key: string)
	local arr = ForestData.chunks[key]
	if not arr then
		return
	end
	local model = Instance.new("Model")
	model.Name = key
	local collidable = {}
	for i = 1, #arr, STRIDE do
		local typeId = arr[i]
		local x, y, z = arr[i + 1] / 10, arr[i + 2] / 10, arr[i + 3] / 10
		local isFern = typeId == FERN_ID
		if not inClearing(x, z, isFern) then
			local p = templates[typeId]:Clone()
			local s = arr[i + 7] / 100
			p.Size = templates[typeId].Size * s
			p.Color = ForestData.PALETTE[arr[i + 8]] -- per-tree shade from the palette
			p.CFrame = CFrame.new(x, y, z)
				* CFrame.fromEulerAnglesYXZ(math.rad(arr[i + 5]), math.rad(arr[i + 4]), math.rad(arr[i + 6]))
			p.Parent = model
			if not isFern then
				table.insert(collidable, p)
			end
		end
	end
	model.Parent = root
	loaded[key] = { model = model, collidable = collidable, colliding = false, version = clearingsVersion }
end

local function chunkDistToPoint(cx: number, cz: number, px: number, pz: number): number
	-- distance from point to the cell's rectangle (0 when inside)
	local x0, z0 = cx * CHUNK, cz * CHUNK
	local dx = math.max(x0 - px, 0, px - (x0 + CHUNK))
	local dz = math.max(z0 - pz, 0, pz - (z0 + CHUNK))
	return math.sqrt(dx * dx + dz * dz)
end

task.spawn(function()
	readClearings()
	ReplicatedStorage.ForestData:GetAttributeChangedSignal("Clearings"):Connect(readClearings)
	applyTier()

	-- build worker: budgeted, so chunk-building never hitches a frame
	task.spawn(function()
		while true do
			local n = 0
			while n < PerfConfig.CHUNK_BUDGET_PER_STEP and #buildQueue > 0 do
				local key = table.remove(buildQueue, 1) :: string
				queued[key] = nil
				if not loaded[key] then
					buildChunk(key)
					n += 1
				end
			end
			task.wait(0.1)
		end
	end)

	-- main loop: decide which chunks live, which collide, which die
	while true do
		local char = player.Character
		local hrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if hrp then
			local px, pz = hrp.Position.X, hrp.Position.Z
			local R = tier.forestRadius
			local cMin, cMax = math.floor((px - R) / CHUNK), math.floor((px + R) / CHUNK)
			local zMin, zMax = math.floor((pz - R) / CHUNK), math.floor((pz + R) / CHUNK)

			local want: { [string]: boolean } = {}
			for cx = cMin, cMax do
				for cz = zMin, zMax do
					local key = cx .. "_" .. cz
					if ForestData.chunks[key] and chunkDistToPoint(cx, cz, px, pz) <= R then
						want[key] = true
						local lc = loaded[key]
						if lc and lc.version ~= clearingsVersion then
							lc.model:Destroy() -- clearing changed: rebuild
							loaded[key] = nil
							lc = nil
						end
						if not lc and not queued[key] then
							queued[key] = true
							table.insert(buildQueue, key)
						end
					end
				end
			end

			for key, lc in loaded do
				if not want[key] then
					lc.model:Destroy()
					loaded[key] = nil
				else
					-- local collision only near the player (player physics is client-owned)
					local cx, cz = key:match("^(-?%d+)_(-?%d+)$")
					local shouldCollide = chunkDistToPoint(tonumber(cx) :: number, tonumber(cz) :: number, px, pz)
						<= PerfConfig.COLLIDE_RADIUS
					if shouldCollide ~= lc.colliding then
						lc.colliding = shouldCollide
						for _, p in lc.collidable do
							p.CanCollide = shouldCollide
						end
					end
				end
			end
		end
		task.wait(0.25)
	end
end)

-- ============================ adaptive tier ============================
task.spawn(function()
	local acc, frames, lastSwitch = 0, 0, os.clock()
	RunService.RenderStepped:Connect(function(dt)
		acc += dt
		frames += 1
	end)
	while true do
		task.wait(PerfConfig.ADAPT.WINDOW)
		if frames > 0 and os.clock() - lastSwitch >= PerfConfig.ADAPT.COOLDOWN then
			local fps = frames / acc
			local idx = table.find(PerfConfig.ORDER, tierName) :: number
			if fps > PerfConfig.ADAPT.UP_FPS and idx < #PerfConfig.ORDER then
				tierName = PerfConfig.ORDER[idx + 1]
				applyTier()
				lastSwitch = os.clock()
			elseif fps < PerfConfig.ADAPT.DOWN_FPS and idx > 1 then
				tierName = PerfConfig.ORDER[idx - 1]
				applyTier()
				lastSwitch = os.clock()
			end
		end
		acc, frames = 0, 0
	end
end)

-- ============================ light budget ============================
-- Keep only the nearest-N PointLights enabled locally (braziers etc. replicate from
-- the server; a phone doesn't need 15 dynamic lights).
task.spawn(function()
	while true do
		task.wait(2)
		local char = player.Character
		local hrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if hrp then
			local lights: { { l: PointLight, d: number } } = {}
			for _, d in workspace:GetDescendants() do
				if d:IsA("PointLight") then
					local parent = d.Parent
					if parent and parent:IsA("BasePart") then
						table.insert(lights, { l = d, d = (parent.Position - hrp.Position).Magnitude })
					end
				end
			end
			table.sort(lights, function(a, b)
				return a.d < b.d
			end)
			for i, e in lights do
				e.l.Enabled = i <= tier.maxLocalLights
			end
		end
	end
end)

print("[ForestClient] booted (chunki " .. CHUNK .. ", " .. tierName .. ")")
