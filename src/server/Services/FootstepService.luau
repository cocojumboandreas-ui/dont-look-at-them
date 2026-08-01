--!strict
-- FootstepService — footsteps for the CANNIBAL ONLY. The player's footsteps are
-- the engine's built-in Running sound (RbxCharacterSounds); creating a second sound
-- here caused a DOUBLE step. NPCs get no default sounds, so their steps are ours:
-- cadence by movement, RollOffMaxDistance 60 — you hear him before you see him.
-- Player material differentiation lives on the client (it repoints Running).

local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Players = game:GetService("Players")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local FootstepConfig = require(ReplicatedStorage.Shared.Content.FootstepConfig)
local PerfConfig = require(ReplicatedStorage.Shared.Content.PerfConfig)

local FootstepService = ServiceRegistry.register({ Name = "FootstepService" })
FootstepService._acc = {} :: { [BasePart]: number }

-- AI LOD: no player within earshot -> skip the whole cannibal (RollOff is 60,
-- FOOTSTEP_RANGE 80 keeps a margin).
local function anyPlayerNear(hrp: BasePart): boolean
	local r2 = PerfConfig.FOOTSTEP_RANGE * PerfConfig.FOOTSTEP_RANGE
	for _, player in ipairs(Players:GetPlayers()) do
		local char = player.Character
		local phrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if phrp then
			local d = phrp.Position - hrp.Position
			if d.X * d.X + d.Y * d.Y + d.Z * d.Z < r2 then
				return true
			end
		end
	end
	return false
end

local function soundFor(material: Enum.Material): string
	local id = FootstepConfig.byMaterial[material.Name]
	if id and id ~= "" then
		return id
	end
	return FootstepConfig.default
end

local function playStep(hrp: BasePart, material: Enum.Material)
	local snd = hrp:FindFirstChild("Footstep") :: Sound?
	if not snd then
		snd = Instance.new("Sound")
		snd.Name = "Footstep"
		snd.RollOffMode = Enum.RollOffMode.InverseTapered
		snd.RollOffMaxDistance = 60 -- hear him coming
		snd.Volume = 0.5
		snd.Parent = hrp
	end
	snd.SoundId = soundFor(material)
	snd:Play()
end

function FootstepService:Start()
	RunService.Heartbeat:Connect(function(dt)
		for _, npc in ipairs(CollectionService:GetTagged("Cannibal")) do
			local hrp = npc:FindFirstChild("HumanoidRootPart") :: BasePart?
			local hum = npc:FindFirstChildOfClass("Humanoid")
			if hrp and hum and anyPlayerNear(hrp) then
				local moving = hum.FloorMaterial ~= Enum.Material.Air
					and hrp.AssemblyLinearVelocity.Magnitude > 2
				local acc = self._acc[hrp] or 0
				if moving then
					acc += dt
					if acc >= 0.4 then -- cannibal walks (WalkSpeed 14)
						acc = 0
						playStep(hrp, hum.FloorMaterial)
					end
				else
					acc = 0
				end
				self._acc[hrp] = acc
			end
		end
	end)
	print("[FootstepService] gotowy (kanibal; kroki gracza = silnik)")
end

return FootstepService
