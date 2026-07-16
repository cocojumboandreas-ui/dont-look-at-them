--!strict
-- FootstepService — you hear him before you see him. Footsteps for players AND
-- cannibals, keyed by the material underfoot, cadence tied to walk/sprint.
-- The cannibal's sound carries ~60 studs (RollOffMaxDistance) on purpose.
--
-- SOUND IDS: the Creator Store is auth-locked here (no ROBLOX_OPEN_CLOUD_API_KEY,
-- same as asset upload), so I can't fetch/verify per-material rbxassetid values.
-- I refuse to guess garbage. The table below is wired to the ENGINE'S BUILT-IN
-- footstep (real, free, always present) for every material as a working base —
-- swap in 4 verified ids (grass/sand/water/rock) the moment they exist.

local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local FootstepService = ServiceRegistry.register({ Name = "FootstepService" })

local DEFAULT = "rbxasset://sounds/action_footsteps_plastic.mp3" -- engine built-in

-- TODO(audio): distinct per-material ids once Creator Store auth exists.
local MATERIAL_SOUND: { [Enum.Material]: string } = {
	[Enum.Material.Grass] = DEFAULT, -- szelest trawy
	[Enum.Material.Sand] = DEFAULT, -- chrzest piachu
	[Enum.Material.Water] = DEFAULT, -- plusk
	[Enum.Material.Rock] = DEFAULT, -- kamien
}

FootstepService._acc = {} :: { [BasePart]: number } -- per-HRP step accumulator

local function playStep(hrp: BasePart, material: Enum.Material, roll: number)
	local id = MATERIAL_SOUND[material] or DEFAULT
	if id == "" then
		return -- no verified id for this material -> silent, never garbage
	end
	local snd = hrp:FindFirstChild("Footstep") :: Sound?
	if not snd then
		snd = Instance.new("Sound")
		snd.Name = "Footstep"
		snd.RollOffMode = Enum.RollOffMode.InverseTapered
		snd.Volume = 0.5
		snd.Parent = hrp
	end
	snd.RollOffMaxDistance = roll
	snd.SoundId = id
	snd:Play()
end

function FootstepService:Start()
	local Sprint = ServiceRegistry.get("SprintService")

	RunService.Heartbeat:Connect(function(dt)
		-- collect walking entities: players (roll 20) + cannibals (roll 60)
		local ents = {}
		for _, p in ipairs(Players:GetPlayers()) do
			local char = p.Character
			local hrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
			local hum = char and char:FindFirstChildOfClass("Humanoid")
			if hrp and hum then
				table.insert(ents, { hrp = hrp, hum = hum, sprint = Sprint:IsSprinting(p), roll = 20 })
			end
		end
		for _, npc in ipairs(CollectionService:GetTagged("Cannibal")) do
			local hrp = npc:FindFirstChild("HumanoidRootPart") :: BasePart?
			local hum = npc:FindFirstChildOfClass("Humanoid")
			if hrp and hum then
				table.insert(ents, { hrp = hrp, hum = hum, sprint = false, roll = 60 })
			end
		end

		for _, e in ipairs(ents) do
			local moving = e.hum.FloorMaterial ~= Enum.Material.Air
				and e.hrp.AssemblyLinearVelocity.Magnitude > 2
			local acc = self._acc[e.hrp] or 0
			if moving then
				acc += dt
				local interval = e.sprint and 0.3 or 0.45
				if acc >= interval then
					acc = 0
					playStep(e.hrp, e.hum.FloorMaterial, e.roll)
				end
			else
				acc = 0
			end
			self._acc[e.hrp] = acc
		end
	end)
	print("[FootstepService] gotowy (dzwiek wbudowany — per-material czeka na ID)")
end

return FootstepService
