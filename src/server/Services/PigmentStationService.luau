--!strict
-- PigmentStationService — a clay bowl on every PigmentPit marker. Hold E to paint.
-- Family comes from the marker NAME (PigmentPit_Popiol_02 -> "Popiol"), which is
-- the generator's contract — no new tag invented.

local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local PigmentConfig = require(ReplicatedStorage.Shared.Content.PigmentConfig)

local PigmentStationService = ServiceRegistry.register({ Name = "PigmentStationService" })

local FAMILY_COLOR: { [string]: Color3 } = {
	Ochra = PigmentConfig.COLOR_OCHRA,
	Popiol = PigmentConfig.COLOR_POPIOL,
	Sol = PigmentConfig.COLOR_SOL,
	Mech = PigmentConfig.COLOR_MECH,
}

local function familyFromName(name: string): string?
	for fam in pairs(FAMILY_COLOR) do
		if name:find(fam) then
			return fam
		end
	end
	return nil
end

function PigmentStationService:Start()
	local MarkerService = ServiceRegistry.get("MarkerService")
	local PigmentService = ServiceRegistry.get("PigmentService")

	local old = Workspace:FindFirstChild("PigmentStations")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "PigmentStations"
	folder.Parent = Workspace

	local built = 0
	for _, marker in ipairs(MarkerService:GetByTag("PigmentPit")) do
		local family = familyFromName(marker.Name)
		if not family then
			warn("[PigmentStationService] nie rozpoznano rodziny z nazwy: " .. marker.Name)
			continue
		end
		local groundY = marker.Position.Y - 2 -- marker sits at surface + 2

		local bowl = Instance.new("Part")
		bowl.Name = "PigmentBowl_" .. family
		bowl.Shape = Enum.PartType.Cylinder
		bowl.Size = Vector3.new(1.5, 6, 6) -- cylinder axis = local X (height 1.5), diameter 6
		bowl.Color = FAMILY_COLOR[family]
		bowl.Material = Enum.Material.Slate
		bowl.Anchored = true
		bowl.CanCollide = false
		-- rotate so the flat faces are horizontal (axis -> world up)
		bowl.CFrame = CFrame.new(marker.Position.X, groundY + 0.75, marker.Position.Z)
			* CFrame.Angles(0, 0, math.pi / 2)
		bowl.Parent = folder

		local prompt = Instance.new("ProximityPrompt")
		prompt.ActionText = "Pomaluj sie"
		prompt.ObjectText = family
		prompt.HoldDuration = 2.5
		prompt.MaxActivationDistance = 8
		prompt.RequiresLineOfSight = false
		prompt.Parent = bowl
		prompt.Triggered:Connect(function(player)
			PigmentService:Apply(player, family)
			print(string.format("[PigmentStation] %s pomalowany na %s", player.Name, family))
		end)
		built += 1
	end
	print(string.format("[PigmentStationService] misy pigmentu: %d", built))
end

return PigmentStationService
