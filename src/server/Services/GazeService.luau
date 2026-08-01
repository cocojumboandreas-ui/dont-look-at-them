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
local PerfConfig = require(ReplicatedStorage.Shared.Content.PerfConfig)

local GazeService = ServiceRegistry.register({ Name = "GazeService" })

-- suspicion[cannibalModel][player] = number 0..1
GazeService._susp = {} :: { [Model]: { [Player]: number } }
-- per-cannibal render state (joint rotation + one-shot flags)
GazeService._state = {} :: { [Model]: any }

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function looksAt(fromLook: Vector3, dir: Vector3, dot: number): boolean
	return flat(fromLook).Unit:Dot(flat(dir).Unit) > dot
end

local function smoothstep(edge0: number, edge1: number, x: number): number
	local tt = math.clamp((x - edge0) / (edge1 - edge0), 0, 1)
	return tt * tt * (3 - 2 * tt)
end

-- Threshold cues — you HEAR him notice you, no need to look. Placeholder voice is
-- the engine's built-in "uuhhh" at falling pitch (Creator Store is auth-locked).
local CUE_SOUND = "rbxasset://sounds/uuhhh.mp3"
local CUE = {
	[1] = { speed = 1.05, vol = 0.35 }, -- STAGE_1: a short quiet grunt ("heard something")
	[2] = { speed = 0.75, vol = 0.55 }, -- STAGE_2: lower, clearer ("searching")
	[4] = { speed = 0.45, vol = 1.0 }, -- STAGE_4: the scream (starts chasing)
}

local function playCue(hrp: BasePart, stage: number)
	local c = CUE[stage]
	if not c then
		return
	end
	local snd = hrp:FindFirstChild("Cue") :: Sound?
	if not snd then
		snd = Instance.new("Sound")
		snd.Name = "Cue"
		snd.RollOffMode = Enum.RollOffMode.InverseTapered
		snd.RollOffMaxDistance = 50
		snd.Parent = hrp
	end
	snd.SoundId = CUE_SOUND
	snd.PlaybackSpeed = c.speed
	snd.Volume = c.vol
	snd:Play()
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
			chasing = false, chaseTarget = nil, chaseStart = 0, losLostAt = nil,
			cued = 0, nextHeadTurn = 0, headYaw = 0, headReturnAt = nil,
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
	for npc, perNpc in pairs(self._susp) do
		perNpc[player] = 0
		local st = self._state[npc]
		if st and st.chasing and st.chaseTarget == player then
			st.chasing = false -- painting / getting caught also ends the chase
			st.losLostAt = nil
		end
	end
end

-- AI LOD: a cannibal with no player within AI_ACTIVE_RANGE sleeps — no suspicion
-- math, no raycasts, no joint lerps. Gaze gameplay lives inside GAZE_RANGE (80),
-- so 160 is a safe margin; a mid-chase cannibal never sleeps. This is what lets
-- four+ camps of cannibals coexist without the server paying for all of them.
local function anyPlayerNear(nroot: BasePart): boolean
	local r2 = PerfConfig.AI_ACTIVE_RANGE * PerfConfig.AI_ACTIVE_RANGE
	for _, player in ipairs(Players:GetPlayers()) do
		local char = player.Character
		local phrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if phrp then
			local d = phrp.Position - nroot.Position
			if d.X * d.X + d.Y * d.Y + d.Z * d.Z < r2 then
				return true
			end
		end
	end
	return false
end

function GazeService:_step(dt: number)
	local t = os.clock()
	for _, npc in ipairs(CollectionService:GetTagged("Cannibal")) do
		local st = self._state[npc]
		local chasing = st ~= nil and st.chasing
		local nroot = npc:FindFirstChild("HumanoidRootPart") :: BasePart?
		if chasing or (nroot and anyPlayerNear(nroot)) then
			self:_updateCannibal(npc, dt, t)
		end
	end
end

-- Stage 0-3 head/torso pose targets (the calm dance).
local function poseStages(s: number, targetPos: Vector3?, nroot: BasePart, t: number): (CFrame, CFrame)
	local slouch = 0.12
	if s < GazeConfig.STAGE_1 then
		return CFrame.Angles(0, 0.15 * math.sin(t * 1.2), 0), CFrame.Angles(slouch, 0, 0)
	elseif s < GazeConfig.STAGE_2 then
		return CFrame.identity, CFrame.Angles(slouch, 0, 0)
	elseif s < GazeConfig.STAGE_3 then
		local yaw = targetPos and math.clamp(yawToward(nroot, targetPos), -1.4, 1.4) or 0
		return CFrame.Angles(0, yaw, 0), CFrame.Angles(slouch, 0, 0)
	else
		local yaw = targetPos and math.clamp(yawToward(nroot, targetPos), -1.5, 1.5) or 0
		return CFrame.identity, CFrame.Angles(0, yaw, 0)
	end
end

-- One cannibal per frame. CALM = suspicion + pose. Once suspicion hits STAGE_4 he
-- latches into a CHASE STATE: suspicion is frozen and IGNORED (he already knows);
-- the chase ends only on its own exits, so mutual gaze can't pin it forever.
function GazeService:_updateCannibal(npc: Model, dt: number, t: number)
	local nroot = npc:FindFirstChild("HumanoidRootPart") :: BasePart?
	local nhead = npc:FindFirstChild("Head") :: BasePart?
	local neck = nroot and nroot:FindFirstChild("Neck") :: Motor6D?
	local waist = nroot and nroot:FindFirstChild("Waist") :: Motor6D?
	if not (nroot and nhead and neck and waist) then
		return
	end

	local st = getState(npc)
	if not st.neckBase then
		st.neckBase = neck.C0
		st.waistBase = waist.C0
		st.hum = npc:FindFirstChildOfClass("Humanoid")
		st.startCFrame = npc:GetAttribute("HomeCF") or nroot.CFrame
		st.startPos = st.startCFrame.Position
		st.lastPos = nroot.Position
		st.lastProgress = t
	end

	local perNpc = self._susp[npc]
	if not perNpc then
		perNpc = {}
		self._susp[npc] = perNpc
	end

	local neckTarget, waistTarget = CFrame.identity, CFrame.identity
	local returningHome = false

	if st.chasing then
		-- CHASE STATE — suspicion frozen at 1.0, gaze ignored.
		local target = st.chaseTarget :: Player
		perNpc[target] = 1.0
		local tChar = target and target.Character
		local tRoot = tChar and tChar:FindFirstChild("HumanoidRootPart") :: BasePart?
		local tHead = tChar and tChar:FindFirstChild("Head") :: BasePart?

		local dist = tRoot and flat(nroot.Position - tRoot.Position).Magnitude or math.huge
		local caught = tRoot ~= nil and dist < 4.5
		local timedOut = (t - st.chaseStart) > GazeConfig.CHASE_TIMEOUT
		local tooFar = dist > GazeConfig.CHASE_GIVEUP_DIST

		local hasLos = tRoot ~= nil and tHead ~= nil and visible(nhead.Position, tHead.Position, npc, tChar :: Model)
		if hasLos then
			st.losLostAt = nil
		elseif not st.losLostAt then
			st.losLostAt = t
		end
		local lostLos = st.losLostAt ~= nil and (t - st.losLostAt) > GazeConfig.CHASE_LOS_GRACE

		if caught then
			self._session:Lose(target) -- Lose -> ResetPlayer zeroes + ends the chase
			st.chasing = false
			perNpc[target] = 0
		elseif not tRoot or timedOut or tooFar or lostLos then
			-- give up: he SAW you (susp 0.3), but he is done chasing
			st.chasing = false
			st.losLostAt = nil
			perNpc[target] = GazeConfig.CHASE_EXIT_SUSP
		elseif t - st.lastMove >= 0.4 then
			-- keep chasing: refresh MoveTo every 0.4 s (no pathfinding)
			st.lastMove = t
			if st.hum then
				st.hum:MoveTo(Vector3.new(tRoot.Position.X, nroot.Position.Y, tRoot.Position.Z))
			end
		end
	else
		-- CALM — suspicion for every player, find the top threat
		local topSusp, topPlayer = 0, nil :: Player?
		for _, player in ipairs(Players:GetPlayers()) do
			local char = player.Character
			local phrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
			local phead = char and char:FindFirstChild("Head") :: BasePart?
			local susp = perNpc[player] or 0
			if phrp and phead then
				local toNpc = flat(nroot.Position - phrp.Position)
				local dist = toNpc.Magnitude
				local vis = dist < GazeConfig.GAZE_RANGE
					and visible(phead.Position, nhead.Position, char :: Model, npc)
				-- staring is a tight ACT; being seen is his wide peripheral vision
				local iLook = looksAt(phrp.CFrame.LookVector, toNpc, GazeConfig.PLAYER_GAZE_DOT)
				local heLooks = looksAt(nhead.CFrame.LookVector, phrp.Position - nroot.Position, GazeConfig.NPC_SEE_DOT)
				local onWidziMnie = heLooks and vis
				local rise = 0
				if iLook and vis then
					rise += onWidziMnie and GazeConfig.RISE_MUTUAL or GazeConfig.RISE_BASE
				end
				if onWidziMnie then
					local dryness = 1 - self._pigment:GetWetness(player)
					rise += dryness * PigmentConfig.PASSIVE_MAX
				end
				-- distance weight (both terms): from 80 studs he can't see your eyes;
				-- the tension lives up close. Lets you approach and aim from afar.
				rise *= 1 - smoothstep(GazeConfig.GAZE_NEAR, GazeConfig.GAZE_RANGE, dist)
				susp += (rise > 0) and (rise * dt) or (-GazeConfig.DECAY * dt)
			else
				susp -= GazeConfig.DECAY * dt
			end
			susp = math.clamp(susp, 0, 1)
			perNpc[player] = susp
			if susp > topSusp then
				topSusp, topPlayer = susp, player
			end
		end

		if topSusp >= GazeConfig.STAGE_4 and topPlayer then
			-- ENTER CHASE
			st.chasing = true
			st.chaseTarget = topPlayer
			st.chaseStart = t
			st.losLostAt = nil
			st.lastMove = 0
			perNpc[topPlayer] = 1.0
			if st.cued < 4 then
				playCue(nroot, 4) -- the scream
			end
			st.cued = 4
		else
			-- threshold cue with HYSTERESIS: play once on an upward crossing; disarm
			-- only after dropping below (threshold - CUE_HYSTERESIS). The dance moves
			-- in and out of a threshold many times per approach — each real crossing
			-- should sound, jitter around the edge should not.
			local hys = GazeConfig.CUE_HYSTERESIS
			if st.cued < 1 and topSusp >= GazeConfig.STAGE_1 then
				st.cued = 1
				playCue(nroot, 1)
			end
			if st.cued < 2 and topSusp >= GazeConfig.STAGE_2 then
				st.cued = 2
				playCue(nroot, 2)
			end
			if st.cued >= 2 and topSusp < GazeConfig.STAGE_2 - hys then
				st.cued = 1
			end
			if st.cued >= 1 and topSusp < GazeConfig.STAGE_1 - hys then
				st.cued = 0
			end

			local tChar = topPlayer and topPlayer.Character
			local tHead = tChar and tChar:FindFirstChild("Head") :: BasePart?
			neckTarget, waistTarget = poseStages(topSusp, tHead and tHead.Position or nil, nroot, t)

			-- IDLE when calm, so STAGE_1 freezing MEANS something. Movement catches
			-- the eye; the sudden stillness is the tell you can see peripherally.
			if topSusp < GazeConfig.STAGE_1 then
				if t >= st.nextHeadTurn then
					st.headYaw = (math.random() * 2 - 1) * 0.61 -- +/-35 deg, random side
					st.headReturnAt = t + 2
					st.nextHeadTurn = t + 6
				end
				if st.headReturnAt and t >= st.headReturnAt then
					st.headYaw = 0
					st.headReturnAt = nil
				end
				neckTarget = CFrame.Angles(0, st.headYaw, 0)
				waistTarget = CFrame.Angles(0.12, 0.21 * math.sin(t * (2 * math.pi / 4)), 0) -- ~4 s sway
			end

			if flat(nroot.Position - st.startPos).Magnitude > 3 then
				returningHome = true
			end
		end
	end

	local homeDist = flat(nroot.Position - st.startPos).Magnitude
	if st.chasing or returningHome then
		neckTarget = CFrame.identity
		waistTarget = CFrame.identity
	end
	if returningHome and st.hum then
		st.hum:MoveTo(st.startPos)
	elseif not st.chasing then
		-- calm and home: pin the ritual pose so the walkable rig can't drift or
		-- rotate off — the camp layout depends on them facing the fire.
		nroot.CFrame = st.startCFrame
	end

	-- watchdog: stuck while walking HOME (not chasing) for >5 s -> hard reset
	if (nroot.Position - st.lastPos).Magnitude > 1 then
		st.lastPos = nroot.Position
		st.lastProgress = t
	end
	if returningHome and homeDist > 3 and (t - st.lastProgress) > 5 then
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
