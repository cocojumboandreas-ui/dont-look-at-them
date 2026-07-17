--!strict
-- SessionService — the session photo buffer (NO persistence; die and it's gone).
-- This is the stake: photos are worth something only once banked at the wreck,
-- and getting caught wipes the run.

local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local SessionService = ServiceRegistry.register({ Name = "SessionService" })

-- [player] = { { family = string, angle = string, at = number }, ... }
SessionService._buf = {} :: { [Player]: { any } }

function SessionService:Count(player: Player): number
	local b = self._buf[player]
	return b and #b or 0
end

-- push the "zdjecia: N" number to the client's corner label
function SessionService:_pushCount(player: Player)
	if self._countRemote then
		self._countRemote:FireClient(player, self:Count(player))
	end
end

function SessionService:Add(player: Player, entry: any)
	self._buf[player] = self._buf[player] or {}
	table.insert(self._buf[player], entry)
	self:_pushCount(player)
end

function SessionService:Bank(player: Player)
	local n = self:Count(player)
	print(string.format("[Wrak] zbankowano %d zdjec", n))
	self._buf[player] = nil
	self:_pushCount(player)
end

function SessionService:Lose(player: Player)
	local n = self:Count(player)
	print(string.format("[Wrak] STRACONE: %d zdjec", n))
	self._buf[player] = nil
	-- back to the beach at the wreck
	local char = player.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local spawn = Workspace:FindFirstChild("SpawnLocation")
	if hrp and spawn then
		hrp.CFrame = spawn.CFrame + Vector3.new(0, 3, 0)
	end
	-- the clay stays on the island: wetness 0
	self._pigment:Reset(player)
	-- every cannibal forgets this player and walks home (fixes the frozen-chaser)
	self._gaze:ResetPlayer(player)
	self:_pushCount(player)
end

function SessionService:Start()
	self._pigment = ServiceRegistry.get("PigmentService")
	self._gaze = ServiceRegistry.get("GazeService")

	local countRemote = ReplicatedStorage:FindFirstChild("PhotoCount")
	if not countRemote then
		countRemote = Instance.new("RemoteEvent")
		countRemote.Name = "PhotoCount"
		countRemote.Parent = ReplicatedStorage
	end
	self._countRemote = countRemote
	Players.PlayerAdded:Connect(function(player)
		self:_pushCount(player) -- seed the label at 0 on join
	end)

	-- the wreck (bank point) is now the real helicopter — HeliWreckService builds it
	-- at the same spot (Extraction +12 studs) and owns the "Zapisz zdjecia" prompt,
	-- which calls this service's :Bank. SessionService keeps only the buffer + counts.

	Players.PlayerRemoving:Connect(function(player)
		self._buf[player] = nil
	end)
	print("[SessionService] gotowy (wrak = punkt banku)")
end

return SessionService
