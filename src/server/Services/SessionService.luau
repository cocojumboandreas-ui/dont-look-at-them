--!strict
-- SessionService — the session photo buffer (NO persistence; die and it's gone).
-- This is the stake: photos are worth something only once banked at the wreck,
-- and getting caught wipes the run.

local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local SessionService = ServiceRegistry.register({ Name = "SessionService" })

-- [player] = { { cardId, family, cardType, quality, angle, at }, ... }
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
	local buf = self._buf[player]
	local n = buf and #buf or 0
	if n == 0 then
		print("[Wrak] nic do zbankowania")
		if self._bankRemote then
			self._bankRemote:FireClient(player, { banked = 0, newCards = 0, upgraded = 0 })
		end
		return
	end

	-- commit the run's cards into the persistent journal, THEN drop the buffer
	local summary = self._journal:Commit(player, buf)
	self._buf[player] = nil

	local newCards, upgraded = 0, 0
	for _, s in summary do
		if s.isNew then
			newCards += 1
		elseif s.upgraded then
			upgraded += 1
		end
	end
	print(string.format("[Wrak] zbankowano %d zdjec (%d nowych kart, %d ulepszen)", n, newCards, upgraded))
	if self._bankRemote then
		self._bankRemote:FireClient(player, { banked = n, newCards = newCards, upgraded = upgraded })
	end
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

local function ensureRemote(name: string): RemoteEvent
	local r = ReplicatedStorage:FindFirstChild(name)
	if not r then
		r = Instance.new("RemoteEvent")
		r.Name = name
		r.Parent = ReplicatedStorage
	end
	return r :: RemoteEvent
end

function SessionService:Start()
	self._pigment = ServiceRegistry.get("PigmentService")
	self._gaze = ServiceRegistry.get("GazeService")
	self._journal = ServiceRegistry.get("JournalService")

	self._countRemote = ensureRemote("PhotoCount")
	self._bankRemote = ensureRemote("PhotoBanked") -- toast: "zbankowano N (X nowych)"
	Players.PlayerAdded:Connect(function(player)
		self:_pushCount(player) -- seed the label at 0 on join
	end)

	-- the bank point is the sprawny helikopter na plazy startowej — ExtractionService
	-- (dawniej HeliWreckService) wiesza na nim prompt "Zapisz zdjecia", ktory wola
	-- to :Bank. SessionService keeps only the buffer + counts.

	Players.PlayerRemoving:Connect(function(player)
		self._buf[player] = nil
	end)
	print("[SessionService] gotowy (wrak = punkt banku)")
end

return SessionService
