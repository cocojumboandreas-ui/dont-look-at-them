--!strict
-- CameraService — the photo. Client presses E and fires an EMPTY RemoteEvent
-- ("I shoot"). The server validates everything itself: target in cone + range,
-- line of sight, and which way the cannibal faces. Zero trust in the client.

local Workspace = game:GetService("Workspace")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local GazeConfig = require(ReplicatedStorage.Shared.Content.GazeConfig)

local CameraService = ServiceRegistry.register({ Name = "CameraService" })

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function visible(fromPos: Vector3, toPos: Vector3, playerChar: Model, npc: Model): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { playerChar }
	params.IgnoreWater = true
	local res = Workspace:Raycast(fromPos, toPos - fromPos, params)
	return res ~= nil and res.Instance:IsDescendantOf(npc)
end

local function ensureRemote(name: string): RemoteEvent
	local r = ReplicatedStorage:FindFirstChild(name)
	if not r then
		r = Instance.new("RemoteEvent")
		r.Name = name
		r.Parent = ReplicatedStorage
	end
	return r
end

function CameraService:Init()
	self._remote = ensureRemote("TakePhoto")
	self._ready = ensureRemote("PhotoReady") -- reticle: server says "this shot counts"
end

function CameraService:Start()
	local Players = game:GetService("Players")
	self._gaze = ServiceRegistry.get("GazeService")
	self._session = ServiceRegistry.get("SessionService")
	self._remote.OnServerEvent:Connect(function(player)
		self:_shoot(player)
	end)

	-- reticle feed: server computes, client draws. A bool, ~7x/s. No suspicion.
	task.spawn(function()
		while true do
			for _, player in ipairs(Players:GetPlayers()) do
				self._ready:FireClient(player, self:_validShot(player))
			end
			task.wait(0.15)
		end
	end)
end

-- Evaluate the current shot: nearest cannibal in cone + range + line of sight, and
-- its facing dot. Returns (best, facing) or nil. Shared by _shoot and the reticle.
function CameraService:_evaluateShot(player: Player): (Model?, number?)
	local char = player.Character
	local phrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local phead = char and char:FindFirstChild("Head") :: BasePart?
	if not (phrp and phead) then
		return nil
	end
	local look = flat(phrp.CFrame.LookVector).Unit

	local best: Model?, bestDist: number? = nil, nil
	for _, npc in ipairs(CollectionService:GetTagged("Cannibal")) do
		local nroot = npc:FindFirstChild("HumanoidRootPart") :: BasePart?
		local nhead = npc:FindFirstChild("Head") :: BasePart?
		if nroot and nhead then
			local toNpc = flat(nroot.Position - phrp.Position)
			local dist = toNpc.Magnitude
			if dist < GazeConfig.PHOTO_RANGE and look:Dot(toNpc.Unit) > GazeConfig.PHOTO_DOT then
				if visible(phead.Position, nhead.Position, char :: Model, npc) then
					if not bestDist or dist < bestDist then
						best, bestDist = npc, dist
					end
				end
			end
		end
	end
	if not best then
		return nil
	end
	local nroot = best:FindFirstChild("HumanoidRootPart") :: BasePart
	local nhead = best:FindFirstChild("Head") :: BasePart
	local dirToPlayer = flat(phrp.Position - nroot.Position).Unit
	local facing = flat(nhead.CFrame.LookVector).Unit:Dot(dirToPlayer)
	return best, facing
end

-- Would a shot right now COUNT? (in frame AND not a front shot) — drives the reticle.
function CameraService:_validShot(player: Player): boolean
	local best, facing = self:_evaluateShot(player)
	return best ~= nil and (facing :: number) <= GazeConfig.PHOTO_FACING_MAX
end

-- The photo. Called by the remote handler and by tests.
function CameraService:_shoot(player: Player)
	local best, facing = self:_evaluateShot(player)
	if not best then
		print("[Aparat] pusto")
		return
	end
	local susp = self._gaze:GetSuspicion(player, best)
	if (facing :: number) > GazeConfig.PHOTO_FACING_MAX then
		print(string.format("[Aparat] PRZODEM - nie liczy sie (facing %.2f, podejrzenie %.2f)", facing, susp))
	else
		local angle = (facing :: number) < -0.3 and "tylem" or "bokiem"
		self._session:Add(player, { family = best:GetAttribute("Family"), angle = angle, at = os.time() })
		print(string.format(
			"[Aparat] KARTA ZALICZONA (%s, facing %.2f, podejrzenie %.2f) (w plecaku: %d)",
			angle, facing, susp, self._session:Count(player)
		))
	end
end

return CameraService
