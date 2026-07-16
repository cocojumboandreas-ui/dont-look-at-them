--!strict
-- GazeService — server-authoritative suspicion. NEVER trusts the client.
-- The client never sends a look direction. In LockFirstPerson the character
-- yaws with the camera, and character yaw is replicated by the SERVER, so
-- HumanoidRootPart.CFrame.LookVector IS the gaze direction. Pitch is ignored;
-- yaw is enough (cannibals stand at eye height).
--
-- The whole interface is the cannibal's body: as suspicion rises it freezes,
-- turns its head, then its torso. No UI, no bar.

local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local GazeConfig = require(ReplicatedStorage.Shared.Content.GazeConfig)
local PigmentConfig = require(ReplicatedStorage.Shared.Content.PigmentConfig)

local GazeService = ServiceRegistry.register({ Name = "GazeService" })

-- suspicion[cannibalModel][player] = number 0..1
GazeService._susp = {} :: { [Model]: { [Player]: number } }
-- per-cannibal render state (joint rotation + one-shot flags)
GazeService._state = {} :: { [Model]: any }

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function looksAt(fromLook: Vector3, dir: Vector3): boolean
	return flat(fromLook).Unit:Dot(flat(dir).Unit) > GazeConfig.GAZE_DOT
end

-- Line of sight: ray from player's head to cannibal's head, excluding the
-- player's own character. Visible only if the ray reaches the cannibal.
local function visible(fromPos: Vector3, toPos: Vector3, playerChar: Model, npc: Model): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { playerChar }
	params.IgnoreWater = true
	local res = Workspace:Raycast(fromPos, toPos - fromPos, params)
	return res ~= nil and res.Instance:IsDescendantOf(npc)
end

-- Signed yaw to rotate npc-forward toward a world point, in the npc's frame.
local function yawToward(npcRoot: BasePart, targetPos: Vector3): number
	local d = flat(targetPos - npcRoot.Position)
	if d.Magnitude < 1e-3 then
		return 0
	end
	local dObj = npcRoot.CFrame:VectorToObjectSpace(d.Unit)
	return math.atan2(-dObj.X, -dObj.Z)
end

local function getState(npc: Model): any
	local s = GazeService._state[npc]
	if not s then
		s = {
			neckR = CFrame.identity, waistR = CFrame.identity,
			neckBase = nil, waistBase = nil,
			hum = nil, startPos = nil, startCFrame = nil,
			lastMove = 0, lastPos = nil, lastProgress = 0,
		}
		GazeService._state[npc] = s
	end
	return s
end

function GazeService:GetSuspicion(player: Player, npc: Model): number
	local perNpc = self._susp[npc]
	return (perNpc and perNpc[player]) or 0
end

-- Wipe a player's suspicion across ALL cannibals (called on Lose). Each then
-- walks home, since nothing threatens it any more.
function GazeService:ResetPlayer(player: Player)
	for _, perNpc in pairs(self._susp) do
		perNpc[player] = 0
	end
end

-- Update suspicion for every player x cannibal pair, then pose each cannibal.
function GazeService:_step(dt: number)
	local t = os.clock()
	local players = Players:GetPlayers()

	for _, npc in ipairs(CollectionService:GetTagged("Cannibal")) do
		local nroot = npc:FindFirstChild("HumanoidRootPart") :: BasePart?
		local nhead = npc:FindFirstChild("Head") :: BasePart?
		if not (nroot and nhead) then
			continue
		end

		local perNpc = self._susp[npc]
		if not perNpc then
			perNpc = {}
			self._susp[npc] = perNpc
		end

		local topSusp, topPlayer = 0, nil :: Player?

		for _, player in ipairs(players) do
			local char = player.Character
			local phrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
			local phead = char and char:FindFirstChild("Head") :: BasePart?
			local susp = perNpc[player] or 0

			if phrp and phead then
				local toNpc = flat(nroot.Position - phrp.Position)
				local inRange = toNpc.Magnitude < GazeConfig.GAZE_RANGE
				local vis = inRange and visible(phead.Position, nhead.Position, char :: Model, npc)
				local iLook = looksAt(phrp.CFrame.LookVector, toNpc)
				-- does HE see me? his head LookVector toward me + line of sight + range
				local heLooks = looksAt(nhead.CFrame.LookVector, phrp.Position - nroot.Position)
				local onWidziMnie = heLooks and vis

				local rise = 0
				if iLook and vis then
					-- looking at him raises suspicion (faster if he looks back)
					rise += onWidziMnie and GazeConfig.RISE_MUTUAL or GazeConfig.RISE_BASE
				end
				if onWidziMnie then
					-- PASSIVE: he sees you and your clay has dried -> you read as a stranger,
					-- even if you are NOT looking. Fresh clay (wetness 1) zeroes this out.
					local dryness = 1 - self._pigment:GetWetness(player)
					rise += dryness * PigmentConfig.PASSIVE_MAX
				end

				if rise > 0 then
					susp += rise * dt
				else
					susp -= GazeConfig.DECAY * dt
				end
			else
				susp -= GazeConfig.DECAY * dt
			end

			susp = math.clamp(susp, 0, 1)
			perNpc[player] = susp
			if susp > topSusp then
				topSusp, topPlayer = susp, player
			end
		end

		self:_pose(npc, nroot, topSusp, topPlayer, dt, t)
	end
end

-- Drive Neck/Waist by writing C0 = base * rotation (works with no Animator).
function GazeService:_pose(npc: Model, nroot: BasePart, s: number, driver: Player?, dt: number, t: number)
	local neck = nroot:FindFirstChild("Neck") :: Motor6D?
	local waist = nroot:FindFirstChild("Waist") :: Motor6D?
	if not (neck and waist) then
		return
	end
	local st = getState(npc)
	if not st.neckBase then
		st.neckBase = neck.C0
		st.waistBase = waist.C0
		st.hum = npc:FindFirstChildOfClass("Humanoid")
		st.startPos = nroot.Position
		st.startCFrame = nroot.CFrame
		st.lastPos = nroot.Position
		st.lastProgress = t
	end

	local driverChar = driver and driver.Character
	local driverHead = driverChar and driverChar:FindFirstChild("Head") :: BasePart?
	local target = driverHead and driverHead.Position or nil

	local slouch = 0.12
	local neckTarget, waistTarget

	if s < GazeConfig.STAGE_1 then
		-- calm: gentle head sway, slight slouch
		neckTarget = CFrame.Angles(0, 0.15 * math.sin(t * 1.2), 0)
		waistTarget = CFrame.Angles(slouch, 0, 0)
	elseif s < GazeConfig.STAGE_2 then
		-- stage 1: freeze, head centered, still slouched
		neckTarget = CFrame.identity
		waistTarget = CFrame.Angles(slouch, 0, 0)
	elseif s < GazeConfig.STAGE_3 then
		-- stage 2: head turns toward you
		local yaw = target and math.clamp(yawToward(nroot, target), -1.4, 1.4) or 0
		neckTarget = CFrame.Angles(0, yaw, 0)
		waistTarget = CFrame.Angles(slouch, 0, 0)
	else
		-- stage 3+: torso turns toward you, straightens; head rides the torso
		local yaw = target and math.clamp(yawToward(nroot, target), -1.5, 1.5) or 0
		neckTarget = CFrame.identity
		waistTarget = CFrame.Angles(0, yaw, 0)
	end

	-- STAGE 4 has teeth: he comes for you. Below 1.0 he walks home — the same
	-- dance, one floor up. He never strays more than 120 studs from home.
	local homeVec = Vector3.new(nroot.Position.X - st.startPos.X, 0, nroot.Position.Z - st.startPos.Z)
	local homeDist = homeVec.Magnitude
	local strayed = homeDist > 120
	local hum = st.hum
	local walking = false

	if s >= GazeConfig.STAGE_4 and driver and not strayed then
		-- CHASE: refresh MoveTo toward the driver every 0.4 s (no pathfinding)
		walking = true
		if t - st.lastMove >= 0.4 then
			st.lastMove = t
			if hum and target then
				hum:MoveTo(Vector3.new(target.X, nroot.Position.Y, target.Z))
			end
		end
		local dChar = driver.Character
		local dRoot = dChar and dChar:FindFirstChild("HumanoidRootPart")
		if dRoot and (nroot.Position - dRoot.Position).Magnitude < 4.5 then
			-- Lose() zeroes this player's suspicion across ALL cannibals
			self._session:Lose(driver)
		end
	elseif homeDist > 3 then
		-- RETURN HOME: chase ended, caught, calmed, or strayed too far
		walking = true
		if hum then
			hum:MoveTo(st.startPos)
		end
	end

	if walking then
		neckTarget = CFrame.identity
		waistTarget = CFrame.identity
	end

	-- watchdog: stuck (no progress) while walking home for >5 s -> hard reset
	if (nroot.Position - st.lastPos).Magnitude > 1 then
		st.lastPos = nroot.Position
		st.lastProgress = t
	end
	if walking and homeDist > 3 and (t - st.lastProgress) > 5 then
		nroot.CFrame = st.startCFrame
		st.lastProgress = t
	end

	local alpha = 1 - math.exp(-dt / 0.45) -- ~1.5 s settle
	st.neckR = st.neckR:Lerp(neckTarget, alpha)
	st.waistR = st.waistR:Lerp(waistTarget, alpha)
	neck.C0 = st.neckBase * st.neckR
	waist.C0 = st.waistBase * st.waistR
end

function GazeService:Start()
	self._pigment = ServiceRegistry.get("PigmentService")
	self._session = ServiceRegistry.get("SessionService")
	RunService.Heartbeat:Connect(function(dt)
		-- guard the whole step so one bad frame never kills the loop
		local ok, err = pcall(function()
			self:_step(dt)
		end)
		if not ok then
			warn("[GazeService] step error: " .. tostring(err))
		end
	end)
end

return GazeService
