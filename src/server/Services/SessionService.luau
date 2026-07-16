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

function SessionService:Add(player: Player, entry: any)
	self._buf[player] = self._buf[player] or {}
	table.insert(self._buf[player], entry)
end

function SessionService:Count(player: Player): number
	local b = self._buf[player]
	return b and #b or 0
end

function SessionService:Bank(player: Player)
	local n = self:Count(player)
	print(string.format("[Wrak] zbankowano %d zdjec", n))
	self._buf[player] = nil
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
end

function SessionService:Start()
	self._pigment = ServiceRegistry.get("PigmentService")
	local MarkerService = ServiceRegistry.get("MarkerService")

	-- the wreck: bank point on the Extraction marker (same spot as spawn — you
	-- spawn at the wreck and extract at the wreck).
	local ex = MarkerService:GetOne("Extraction_01")
	if not ex then
		warn("[SessionService] brak markera Extraction_01 — nie stawiam wraku")
	else
		local old = Workspace:FindFirstChild("Wrak")
		if old then
			old:Destroy()
		end
		local wrak = Instance.new("Part")
		wrak.Name = "Wrak"
		wrak.Size = Vector3.new(8, 4, 8)
		wrak.Color = Color3.fromRGB(60, 62, 66)
		wrak.Material = Enum.Material.Metal
		wrak.Anchored = true
		wrak.CanCollide = false -- overlaps the spawn pad; solid would trap the spawn
		wrak.Position = ex.Position
		wrak.Parent = Workspace

		local prompt = Instance.new("ProximityPrompt")
		prompt.ActionText = "Zapisz zdjecia"
		prompt.HoldDuration = 1.5
		prompt.MaxActivationDistance = 10
		prompt.RequiresLineOfSight = false
		prompt.Parent = wrak
		prompt.Triggered:Connect(function(player)
			self:Bank(player)
		end)
	end

	Players.PlayerRemoving:Connect(function(player)
		self._buf[player] = nil
	end)
	print("[SessionService] gotowy (wrak = punkt banku)")
end

return SessionService
