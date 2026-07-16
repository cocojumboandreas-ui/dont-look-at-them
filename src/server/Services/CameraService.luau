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

function CameraService:Init()
	local remote = ReplicatedStorage:FindFirstChild("TakePhoto")
	if not remote then
		remote = Instance.new("RemoteEvent")
		remote.Name = "TakePhoto"
		remote.Parent = ReplicatedStorage
	end
	self._remote = remote
end

function CameraService:Start()
	self._gaze = ServiceRegistry.get("GazeService")
	self._session = ServiceRegistry.get("SessionService")
	self._remote.OnServerEvent:Connect(function(player)
		self:_shoot(player)
	end)
end

-- The photo validation. Called by the remote handler and by tests. The server
-- decides everything from the player's own (server-replicated) character.
function CameraService:_shoot(player: Player)
	local char = player.Character
	local phrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local phead = char and char:FindFirstChild("Head") :: BasePart?
	if not (phrp and phead) then
		return
	end
	local look = flat(phrp.CFrame.LookVector).Unit

	-- pick the nearest cannibal that is in cone + range + line of sight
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
		print("[Aparat] pusto")
		return
	end

	local nroot = best:FindFirstChild("HumanoidRootPart") :: BasePart
	local nhead = best:FindFirstChild("Head") :: BasePart
	local dirToPlayer = flat(phrp.Position - nroot.Position).Unit
	local npcLook = flat(nhead.CFrame.LookVector).Unit
	local facing = npcLook:Dot(dirToPlayer)
	local susp = self._gaze:GetSuspicion(player, best)

	if facing > GazeConfig.PHOTO_FACING_MAX then
		print(string.format("[Aparat] PRZODEM - nie liczy sie (facing %.2f, podejrzenie %.2f)", facing, susp))
	else
		local angle = facing < -0.3 and "tylem" or "bokiem"
		self._session:Add(player, { family = best:GetAttribute("Family"), angle = angle, at = os.time() })
		print(string.format(
			"[Aparat] KARTA ZALICZONA (%s, facing %.2f, podejrzenie %.2f) (w plecaku: %d)",
			angle, facing, susp, self._session:Count(player)
		))
	end
end

return CameraService
