--!strict
-- PigmentService — the clay disguise. Apply paints you a family colour at full
-- wetness; wetness decays to 0 over DRY_TIME. The clock is the drying: you read
-- it ON YOURSELF as the colour fades. No UI.
--
-- Wetness is consumed by GazeService as a suspicion MULTIPLIER (dry = exposed).
-- (No custom rig yet, so we tint the default R15 body parts.)

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local PigmentConfig = require(ReplicatedStorage.Shared.Content.PigmentConfig)

local PigmentService = ServiceRegistry.register({ Name = "PigmentService" })

-- [player] = { family = string, start = number(os.clock) }
PigmentService._data = {} :: { [Player]: { family: string, start: number } }

local FAMILY_COLOR: { [string]: Color3 } = {
	Ochra = PigmentConfig.COLOR_OCHRA,
	Popiol = PigmentConfig.COLOR_POPIOL,
	Sol = PigmentConfig.COLOR_SOL,
	Mech = PigmentConfig.COLOR_MECH,
}

-- torso + head take the family colour; limbs stay skin — matches the cannibal
-- rig, so a fully-painted player reads as one of them from a distance.
local TORSO_HEAD = { "Head", "UpperTorso", "LowerTorso" }
local LIMBS = {
	"LeftUpperArm", "LeftLowerArm", "LeftHand",
	"RightUpperArm", "RightLowerArm", "RightHand",
	"LeftUpperLeg", "LeftLowerLeg", "LeftFoot",
	"RightUpperLeg", "RightLowerLeg", "RightFoot",
}

local function paintList(char: Model, list: { string }, color: Color3)
	for _, name in ipairs(list) do
		local part = char:FindFirstChild(name)
		if part and part:IsA("BasePart") then
			part.Color = color
		end
	end
end

function PigmentService:Apply(player: Player, family: string)
	assert(FAMILY_COLOR[family], "unknown family: " .. tostring(family))
	self._data[player] = { family = family, start = os.clock() }
	-- fresh paint: every cannibal forgets you — he sees his family's colour, sees
	-- one of his own. Ends any chase, drops suspicion to 0 (not a slow 16 s fade).
	ServiceRegistry.get("GazeService"):ResetPlayer(player)
end

function PigmentService:GetWetness(player: Player): number
	local d = self._data[player]
	if not d then
		return 0 -- no clay applied = bare skin = fully exposed
	end
	return math.clamp(1 - (os.clock() - d.start) / PigmentConfig.DRY_TIME, 0, 1)
end

function PigmentService:GetFamily(player: Player): string?
	local d = self._data[player]
	return d and d.family or nil
end

-- Wipe the disguise: wetness 0 (clay stays on the island), colour back to skin.
function PigmentService:Reset(player: Player)
	self._data[player] = nil
	local char = player.Character
	if char then
		paintList(char, TORSO_HEAD, PigmentConfig.COLOR_SKIN)
		paintList(char, LIMBS, PigmentConfig.COLOR_SKIN)
	end
end

-- Tint the character toward the family colour by current wetness.
function PigmentService:_paint(player: Player)
	local d = self._data[player]
	local char = player.Character
	if not (d and char) then
		return
	end
	local col = PigmentConfig.COLOR_SKIN:Lerp(FAMILY_COLOR[d.family], self:GetWetness(player))
	paintList(char, TORSO_HEAD, col)
	paintList(char, LIMBS, PigmentConfig.COLOR_SKIN) -- limbs always skin
end

-- No default name/health billboard over ANY player — identity is hidden by design;
-- the only name a friend ever gets is via gaze (PlayerTagService). Done server-side
-- and authoritatively so there's no per-client race and no flash on respawn.
local function hideOverhead(player: Player)
	local function apply(char: Model)
		local hum = char:FindFirstChildOfClass("Humanoid") or char:WaitForChild("Humanoid", 5)
		if hum and hum:IsA("Humanoid") then
			hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		end
	end
	if player.Character then
		apply(player.Character)
	end
	player.CharacterAdded:Connect(apply)
end

function PigmentService:Start()
	for _, p in ipairs(Players:GetPlayers()) do
		hideOverhead(p)
	end
	Players.PlayerAdded:Connect(hideOverhead)

	RunService.Heartbeat:Connect(function()
		for _, player in ipairs(Players:GetPlayers()) do
			if self._data[player] then
				pcall(function()
					self:_paint(player)
				end)
			end
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		self._data[player] = nil
	end)
end

return PigmentService
