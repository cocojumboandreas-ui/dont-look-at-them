--!strict
-- CameraService — the photo. The shutter comes from the held Aparat Tool
-- (AparatService wires Tool.Activated -> :_shoot); the legacy TakePhoto RemoteEvent
-- still routes here too. The server validates everything itself: camera equipped,
-- target in cone + range, line of sight, and which way the cannibal faces. A shot
-- that counts becomes a CARD (family + type + quality) pushed into the run buffer.
-- Zero trust in the client.

local Workspace = game:GetService("Workspace")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local GazeConfig = require(ReplicatedStorage.Shared.Content.GazeConfig)
local JournalConfig = require(ReplicatedStorage.Shared.Content.JournalConfig)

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

-- Is the player holding the Aparat right now? An equipped Tool parents to the
-- character; this is what gates both the shutter and the viewfinder reticle.
local function hasCamera(player: Player): boolean
	local char = player.Character
	return char ~= nil and char:FindFirstChild("Aparat") ~= nil
end

function CameraService:Init()
	self._remote = ensureRemote("TakePhoto")
	self._ready = ensureRemote("PhotoReady") -- reticle: server says "this shot counts"
	self._taken = ensureRemote("PhotoTaken") -- feedback: shutter result + which card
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
-- its facing dot + distance. Returns (best, facing, dist) or nil. Shared by _shoot
-- and the reticle.
function CameraService:_evaluateShot(player: Player): (Model?, number?, number?)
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
	return best, facing, bestDist
end

-- Would a shot right now COUNT? (camera out AND in frame AND not a front shot) —
-- drives the reticle. Faint dot unless you're actually holding the Aparat.
function CameraService:_validShot(player: Player): boolean
	if not hasCamera(player) then
		return false
	end
	local best, facing = self:_evaluateShot(player)
	return best ~= nil and (facing :: number) <= GazeConfig.PHOTO_FACING_MAX
end

-- The photo. Called by the Aparat's Tool.Activated and by the legacy remote/tests.
function CameraService:_shoot(player: Player)
	if not hasCamera(player) then
		print("[Aparat] brak aparatu w reku")
		self._taken:FireClient(player, { result = "nocam" })
		return
	end
	local best, facing, dist = self:_evaluateShot(player)
	if not best then
		print("[Aparat] pusto")
		self._taken:FireClient(player, { result = "empty" })
		return
	end
	local f = facing :: number
	local susp = self._gaze:GetSuspicion(player, best)
	if f > GazeConfig.PHOTO_FACING_MAX then
		print(string.format("[Aparat] PRZODEM - nie liczy sie (facing %.2f, podejrzenie %.2f)", f, susp))
		self._taken:FireClient(player, { result = "front", facing = f })
		return
	end

	local family = best:GetAttribute("Family") or "Ochra"
	local cardType = best:GetAttribute("CardType") or JournalConfig.DEFAULT_TYPE
	local cardId = JournalConfig.cardId(family, cardType)
	local quality = JournalConfig.Quality(dist :: number, f)
	local angle = f < -0.3 and "tylem" or "bokiem"

	self._session:Add(player, {
		cardId = cardId,
		family = family,
		cardType = cardType,
		quality = quality,
		angle = angle,
		at = os.time(),
	})

	local qName = JournalConfig.quality[quality].display
	print(string.format(
		"[Aparat] KARTA: %s (%s, %s, facing %.2f, podejrzenie %.2f) (w plecaku: %d)",
		cardId, qName, angle, f, susp, self._session:Count(player)
	))
	self._taken:FireClient(player, {
		result = "counted",
		cardId = cardId,
		family = family,
		cardType = cardType,
		quality = quality,
		angle = angle,
	})
end

return CameraService
