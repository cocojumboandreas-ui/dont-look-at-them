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

print("[Client] booted (LPM = zdjecie, Shift = bieg, E = uzyj)")
