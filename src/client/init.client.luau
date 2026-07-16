--!strict
-- Client — first person + input + a minimal DIEGETIC hud. No suspicion bar; the
-- warning is the cannibal's body and voice, not a meter. The client sends no look
-- direction and no target — LMB just says "I shoot", the server decides.

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local player = Players.LocalPlayer
player.CameraMode = Enum.CameraMode.LockFirstPerson

local takePhoto = ReplicatedStorage:WaitForChild("TakePhoto")
local setSprint = ReplicatedStorage:WaitForChild("SetSprint")
local photoReady = ReplicatedStorage:WaitForChild("PhotoReady")
local photoCount = ReplicatedStorage:WaitForChild("PhotoCount")
local readJournal = ReplicatedStorage:WaitForChild("ReadJournal")

-- ============================ input ============================
-- Photo = LEFT MOUSE BUTTON. E is left free for ProximityPrompts (they collide).
UserInputService.InputBegan:Connect(function(input, gameProcessed)
	if gameProcessed then
		return
	end
	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		takePhoto:FireServer()
	elseif input.KeyCode == Enum.KeyCode.LeftShift then
		setSprint:FireServer(true) -- "I want to run"; the server decides the speed
	end
end)

UserInputService.InputEnded:Connect(function(input)
	if input.KeyCode == Enum.KeyCode.LeftShift then
		setSprint:FireServer(false)
	end
end)

-- ============================ hud ============================
local gui = Instance.new("ScreenGui")
gui.Name = "HUD"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.Parent = player:WaitForChild("PlayerGui")

-- viewfinder dot: faint until a shot would COUNT, then solid. Diegetic, not a HUD.
local dot = Instance.new("Frame")
dot.Name = "Reticle"
dot.Size = UDim2.fromOffset(6, 6)
dot.AnchorPoint = Vector2.new(0.5, 0.5)
dot.Position = UDim2.fromScale(0.5, 0.5)
dot.BackgroundColor3 = Color3.new(1, 1, 1)
dot.BackgroundTransparency = 0.7
dot.BorderSizePixel = 0
local corner = Instance.new("UICorner")
corner.CornerRadius = UDim.new(1, 0)
corner.Parent = dot
dot.Parent = gui

-- bottom-right: photo count over one-line controls. White, faint, no frame.
local function cornerLabel(text: string, yOffset: number, textSize: number): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.AnchorPoint = Vector2.new(1, 1)
	l.Position = UDim2.new(1, -12, 1, yOffset)
	l.Size = UDim2.fromOffset(360, textSize + 4)
	l.Font = Enum.Font.Gotham
	l.TextSize = textSize
	l.TextColor3 = Color3.new(1, 1, 1)
	l.TextTransparency = 0.4
	l.TextXAlignment = Enum.TextXAlignment.Right
	l.Text = text
	l.Parent = gui
	return l
end

cornerLabel("LPM - zdjecie    Shift - bieg    E - uzyj", -12, 15)
local countLabel = cornerLabel("zdjecia: 0", -34, 18)

photoReady.OnClientEvent:Connect(function(ready)
	dot.BackgroundTransparency = ready and 0.0 or 0.7
end)
photoCount.OnClientEvent:Connect(function(n)
	countLabel.Text = "zdjecia: " .. tostring(n)
end)

-- ============================ journal ============================
-- Four lines that surface like a thought, not a UI. Once per session.
local JOURNAL = {
	"Nie jedza z glodu. Jedza, zeby pamietac.",
	"Ubierz sie w ich gline, a spojrza przez ciebie.",
	"Ale nie patrz im w oczy. Dla nich to to samo, co ugryzc.",
	"Ja spojrzalem.",
}
local journalShown = false

local function fade(label: TextLabel, from: number, to: number, secs: number)
	local steps = math.max(1, math.floor(secs / 0.03))
	for i = 1, steps do
		label.TextTransparency = from + (to - from) * (i / steps)
		task.wait(0.03)
	end
	label.TextTransparency = to
end

readJournal.OnClientEvent:Connect(function()
	if journalShown then
		return
	end
	journalShown = true

	local jgui = Instance.new("ScreenGui")
	jgui.Name = "Dziennik"
	jgui.ResetOnSpawn = false
	jgui.IgnoreGuiInset = true
	jgui.Parent = player:WaitForChild("PlayerGui")

	local labels = {}
	for i, text in ipairs(JOURNAL) do
		local lbl = Instance.new("TextLabel")
		lbl.BackgroundTransparency = 1
		lbl.Size = UDim2.new(1, 0, 0, 24)
		lbl.Position = UDim2.new(0, 0, 0.70, (i - 1) * 26)
		lbl.Font = Enum.Font.Gotham
		lbl.TextSize = 19
		lbl.TextColor3 = Color3.new(1, 1, 1)
		lbl.TextTransparency = 1
		lbl.TextStrokeTransparency = 0.6
		lbl.Text = text
		lbl.Parent = jgui
		labels[i] = lbl
	end

	task.spawn(function()
		for _, lbl in ipairs(labels) do
			fade(lbl, 1, 0, 0.5)
			task.wait(2)
		end
		task.wait(6)
		for _, lbl in ipairs(labels) do
			task.spawn(function()
				fade(lbl, 0, 1, 1)
			end)
		end
		task.wait(1.1)
		jgui:Destroy()
	end)
end)

-- ==================== player movement audio ====================
-- We drive the player's footsteps + swim sound OURSELVES. The engine's Running
-- loop pitches its sample to ~1.85x and overwrites our SoundId (that's why steps
-- felt too short), and its Swimming is near-silent — so we MUTE both every frame
-- and play our own: discrete steps per material at natural pace, and an audible
-- swim loop. Splash-on-entry and Landing stay with the engine.
local RunService = game:GetService("RunService")
local FootstepConfig = require(ReplicatedStorage.Shared.Content.FootstepConfig)

local function soundIdFor(mat: Enum.Material): string
	local id = FootstepConfig.byMaterial[mat.Name]
	return (id and id ~= "") and id or FootstepConfig.default
end

local function bindMovementAudio(char: Model)
	local hum = char:WaitForChild("Humanoid") :: Humanoid
	local hrp = char:WaitForChild("HumanoidRootPart")
	local engineRun = hrp:WaitForChild("Running", 5) :: Sound?
	local engineSwim = hrp:WaitForChild("Swimming", 5) :: Sound?

	local step = Instance.new("Sound")
	step.Name = "MatStep"
	step.Volume = 0.75
	step.Parent = hrp

	local swim = Instance.new("Sound")
	swim.Name = "SwimLoop"
	swim.SoundId = FootstepConfig.swim
	swim.Looped = true
	swim.Volume = 1
	swim.Parent = hrp

	local acc = 0
	local conn
	conn = RunService.Heartbeat:Connect(function(dt)
		if not hrp.Parent then
			conn:Disconnect()
			return
		end
		-- keep the engine's Running/Swimming muted (it rewrites Volume each frame)
		if engineRun then
			engineRun.Volume = 0
		end
		if engineSwim then
			engineSwim.Volume = 0
		end

		if hum:GetState() == Enum.HumanoidStateType.Swimming then
			if not swim.IsPlaying then
				swim:Play()
			end
			acc = 0
			return
		end
		if swim.IsPlaying then
			swim:Stop()
		end

		local moving = hum.FloorMaterial ~= Enum.Material.Air and hrp.AssemblyLinearVelocity.Magnitude > 2
		if moving then
			acc += dt
			local cadence = (hum.WalkSpeed > 18) and 0.3 or 0.45 -- sprint vs walk
			if acc >= cadence then
				acc = 0
				step.SoundId = soundIdFor(hum.FloorMaterial)
				step:Play()
			end
		else
			acc = 0
		end
	end)
end

if player.Character then
	bindMovementAudio(player.Character)
end
player.CharacterAdded:Connect(bindMovementAudio)

-- ==================== player tags (name on gaze) ====================
-- A friend's name shows ONLY when you look at them — the same 0.94 cone as staring,
-- in range, with clear line of sight. Recognising is an act of risk. NOT a radar:
-- occluded by walls/trees (AlwaysOnTop=false), never through, no arrows, no bars.
local GazeConfig = require(ReplicatedStorage.Shared.Content.GazeConfig)
local playerGui = player:WaitForChild("PlayerGui")
local tagOf = {} -- [otherPlayer] = { gui, label }

local function makeTag(other)
	local gui = Instance.new("BillboardGui")
	gui.Name = "GazeName"
	gui.Size = UDim2.fromOffset(220, 26)
	gui.StudsOffset = Vector3.new(0, 3, 0)
	gui.MaxDistance = GazeConfig.GAZE_RANGE
	gui.AlwaysOnTop = false -- occluded by geometry; recognition, not a radar
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Font = Enum.Font.Gotham
	label.TextSize = 15
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextTransparency = 1
	label.Text = other.DisplayName
	label.Parent = gui
	gui.Parent = playerGui
	return { gui = gui, label = label }
end

Players.PlayerRemoving:Connect(function(p)
	local t = tagOf[p]
	if t then
		t.gui:Destroy()
		tagOf[p] = nil
	end
end)

RunService.Heartbeat:Connect(function(dt)
	local myChar = player.Character
	local myHead = myChar and myChar:FindFirstChild("Head")
	local myHRP = myChar and myChar:FindFirstChild("HumanoidRootPart")
	if not (myHead and myHRP) then
		return
	end
	local look = workspace.CurrentCamera.CFrame.LookVector

	for _, other in ipairs(Players:GetPlayers()) do
		if other ~= player then
			local t = tagOf[other]
			if not t then
				t = makeTag(other)
				tagOf[other] = t
			end
			local oc = other.Character
			local ohead = oc and oc:FindFirstChild("Head")
			local ohrp = oc and oc:FindFirstChild("HumanoidRootPart")
			t.gui.Adornee = ohead

			-- kill the default floating name/health: the ONLY name a friend gets is
			-- ours, and only while looked at. Cheap compare, writes once per character.
			local ohum = oc and oc:FindFirstChildOfClass("Humanoid")
			if ohum and ohum.DisplayDistanceType ~= Enum.HumanoidDisplayDistanceType.None then
				ohum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			end

			local show = false
			if ohead and ohrp then
				local to = ohrp.Position - myHRP.Position
				if to.Magnitude > 0.1 and to.Magnitude < GazeConfig.GAZE_RANGE
					and look:Dot(to.Unit) > GazeConfig.PLAYER_GAZE_DOT then
					local rp = RaycastParams.new()
					rp.FilterType = Enum.RaycastFilterType.Exclude
					rp.FilterDescendantsInstances = { myChar }
					rp.IgnoreWater = true
					local hit = workspace:Raycast(myHead.Position, ohead.Position - myHead.Position, rp)
					show = hit ~= nil and hit.Instance:IsDescendantOf(oc)
				end
			end

			-- fade in ~0.25 s, out ~0.6 s (slower out, so it doesn't flicker)
			local targetT = show and 0.35 or 1
			local a = 1 - math.exp(-dt / ((show and 0.25 or 0.6) * 0.4))
			t.label.TextTransparency += (targetT - t.label.TextTransparency) * a
		end
	end
end)

print("[Client] booted (LPM = zdjecie, Shift = bieg, E = uzyj)")
