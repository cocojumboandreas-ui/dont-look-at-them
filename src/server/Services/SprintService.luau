--!strict
-- SprintService — server-authoritative sprint. The client sends only "I want to
-- run"; the SERVER owns stamina and WalkSpeed (never trust the client's speed).
-- No stamina UI yet — you feel it in slowing down (and, later, breath).

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local SprintService = ServiceRegistry.register({ Name = "SprintService" })

local WALK = 16
local SPRINT = 24
local MAX = 100
local DRAIN = 18 -- stamina/s while sprinting
local REGEN = 12 -- stamina/s while not
local RECOVER = 25 -- after hitting 0, can't sprint until stamina climbs back to this

SprintService._want = {} :: { [Player]: boolean }
SprintService._stam = {} :: { [Player]: number }
SprintService._locked = {} :: { [Player]: boolean }

function SprintService:IsSprinting(player: Player): boolean
	return (self._want[player] and not self._locked[player] and (self._stam[player] or 0) > 0) == true
end

function SprintService:Init()
	local remote = ReplicatedStorage:FindFirstChild("SetSprint")
	if not remote then
		remote = Instance.new("RemoteEvent")
		remote.Name = "SetSprint"
		remote.Parent = ReplicatedStorage
	end
	self._remote = remote
end

function SprintService:Start()
	self._remote.OnServerEvent:Connect(function(player, want)
		self._want[player] = want == true
	end)

	local function seed(p: Player)
		self._stam[p] = MAX
	end
	for _, p in ipairs(Players:GetPlayers()) do
		seed(p)
	end
	Players.PlayerAdded:Connect(seed)
	Players.PlayerRemoving:Connect(function(p)
		self._want[p] = nil
		self._stam[p] = nil
		self._locked[p] = nil
	end)

	RunService.Heartbeat:Connect(function(dt)
		for _, player in ipairs(Players:GetPlayers()) do
			local char = player.Character
			local hum = char and char:FindFirstChildOfClass("Humanoid")
			if not hum then
				continue
			end
			local stam = self._stam[player] or MAX
			if self:IsSprinting(player) then
				stam = math.max(0, stam - DRAIN * dt)
				if stam <= 0 then
					self._locked[player] = true
				end
				hum.WalkSpeed = SPRINT
			else
				stam = math.min(MAX, stam + REGEN * dt)
				if self._locked[player] and stam >= RECOVER then
					self._locked[player] = false
				end
				hum.WalkSpeed = WALK
			end
			self._stam[player] = stam
		end
	end)
	print("[SprintService] gotowy (Shift = sprint, serwer autorytatywny)")
end

return SprintService
