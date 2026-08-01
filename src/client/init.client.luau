--!strict
-- Client — first person + input + a minimal DIEGETIC hud. No suspicion bar; the
-- warning is the cannibal's body and voice, not a meter. The client sends no look
-- direction and no target — LMB just says "I shoot", the server decides.

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local player = Players.LocalPlayer
player.CameraMode = Enum.CameraMode.LockFirstPerson

local setSprint = ReplicatedStorage:WaitForChild("SetSprint")
local photoReady = ReplicatedStorage:WaitForChild("PhotoReady")
local photoCount = ReplicatedStorage:WaitForChild("PhotoCount")
local photoTaken = ReplicatedStorage:WaitForChild("PhotoTaken")
local photoBanked = ReplicatedStorage:WaitForChild("PhotoBanked")
local journalData = ReplicatedStorage:WaitForChild("JournalData")
local readJournal = ReplicatedStorage:WaitForChild("ReadJournal")

-- forward-declared; the collection-journal section below assigns it (J toggles it)
local toggleJournal: () -> ()

-- ============================ input ============================
-- The shutter is the Aparat Tool itself (Tool.Activated fires on the SERVER) — the
-- client sends no shot. Here we handle only sprint (Shift) and the journal (J).
-- E stays free for ProximityPrompts.
UserInputService.InputBegan:Connect(function(input, gameProcessed)
	if gameProcessed then
		return
	end
	if input.KeyCode == Enum.KeyCode.LeftShift then
		setSprint:FireServer(true) -- "I want to run"; the server decides the speed
	elseif input.KeyCode == Enum.KeyCode.J then
		if toggleJournal then
			toggleJournal()
		end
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

cornerLabel("LPM - zdjecie (aparat)   Shift - bieg   E - uzyj   J - dziennik", -12, 15)
local countLabel = cornerLabel("zdjecia: 0", -34, 18)

photoReady.OnClientEvent:Connect(function(ready)
	dot.BackgroundTransparency = ready and 0.0 or 0.7
end)
photoCount.OnClientEvent:Connect(function(n)
	countLabel.Text = "zdjecia: " .. tostring(n)
end)

-- ==================== aparat: viewfinder + migawka ====================
-- The viewfinder frames the shot ONLY while the Aparat is out — holding the camera
-- is a commitment. Corner brackets + the existing centre reticle. A counted shot
-- flashes white + clicks + names the card as a toast.
local TweenService = game:GetService("TweenService")
local JournalConfig = require(ReplicatedStorage.Shared.Content.JournalConfig)

local viewfinder = Instance.new("Frame")
viewfinder.Name = "Viewfinder"
viewfinder.Size = UDim2.fromScale(1, 1)
viewfinder.BackgroundTransparency = 1
viewfinder.Visible = false
viewfinder.Parent = gui

local vfFrame = Instance.new("Frame")
vfFrame.AnchorPoint = Vector2.new(0.5, 0.5)
vfFrame.Position = UDim2.fromScale(0.5, 0.5)
vfFrame.Size = UDim2.fromScale(0.6, 0.6)
vfFrame.BackgroundTransparency = 1
vfFrame.Parent = viewfinder

-- four corner brackets (an L at each corner, extending inward)
local function addBracket(cx: number, cy: number)
	local len, thick = 24, 2
	local h = Instance.new("Frame")
	h.BackgroundColor3 = Color3.new(1, 1, 1)
	h.BackgroundTransparency = 0.25
	h.BorderSizePixel = 0
	h.AnchorPoint = Vector2.new(cx, cy)
	h.Position = UDim2.fromScale(cx, cy)
	h.Size = UDim2.fromOffset(len, thick)
	h.Parent = vfFrame
	local v = h:Clone()
	v.Size = UDim2.fromOffset(thick, len)
	v.Parent = vfFrame
end
addBracket(0, 0)
addBracket(1, 0)
addBracket(0, 1)
addBracket(1, 1)

-- white shutter flash
local flash = Instance.new("Frame")
flash.Name = "Flash"
flash.Size = UDim2.fromScale(1, 1)
flash.BackgroundColor3 = Color3.new(1, 1, 1)
flash.BackgroundTransparency = 1
flash.BorderSizePixel = 0
flash.ZIndex = 50
flash.Parent = gui

local shutter = Instance.new("Sound")
shutter.Name = "Shutter"
shutter.SoundId = "rbxasset://sounds/electronicpingshort.wav" -- placeholder (Creator Store auth-locked)
shutter.Volume = 0.5
shutter.Parent = gui

local function doFlash()
	flash.BackgroundTransparency = 0.15
	TweenService:Create(flash, TweenInfo.new(0.3, Enum.EasingStyle.Quad), { BackgroundTransparency = 1 }):Play()
	if shutter.SoundId ~= "" then
		shutter:Play()
	end
end

-- transient centre-bottom toast
local function toast(text: string, color: Color3)
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.AnchorPoint = Vector2.new(0.5, 1)
	l.Position = UDim2.new(0.5, 0, 0.8, 0)
	l.Size = UDim2.fromOffset(560, 28)
	l.Font = Enum.Font.GothamMedium
	l.TextSize = 20
	l.TextColor3 = color
	l.TextTransparency = 1
	l.TextStrokeTransparency = 0.5
	l.ZIndex = 60
	l.Text = text
	l.Parent = gui
	task.spawn(function()
		for i = 1, 10 do
			l.TextTransparency = 1 - i / 10
			task.wait(0.02)
		end
		task.wait(1.6)
		for i = 1, 15 do
			l.TextTransparency = i / 15
			task.wait(0.03)
		end
		l:Destroy()
	end)
end

photoTaken.OnClientEvent:Connect(function(info)
	if info.result == "counted" then
		doFlash()
		local q = JournalConfig.quality[info.quality]
		toast(
			string.format("%s - %s - %s", info.family or "?", info.cardType or "?", q and q.display or "?"),
			Color3.new(1, 1, 1)
		)
	elseif info.result == "front" then
		toast("przodem - nie liczy sie", Color3.fromRGB(232, 184, 120))
	end
	-- "empty" / "nocam": stay quiet, nothing framed
end)

photoBanked.OnClientEvent:Connect(function(info)
	if info.banked and info.banked > 0 then
		toast(
			string.format("Zbankowano %d  (nowych kart: %d)", info.banked, info.newCards or 0),
			Color3.fromRGB(150, 220, 150)
		)
	else
		toast("nic do zbankowania", Color3.fromRGB(200, 200, 200))
	end
end)

-- viewfinder shows only while the Aparat Tool is equipped (parented to character)
local function watchChar(char: Model)
	local function refresh()
		viewfinder.Visible = char:FindFirstChild("Aparat") ~= nil
	end
	char.ChildAdded:Connect(refresh)
	char.ChildRemoved:Connect(refresh)
	refresh()
end
if player.Character then
	watchChar(player.Character)
end
player.CharacterAdded:Connect(watchChar)

-- ==================== dziennik kolekcji (siatka kart) ====================
-- The Pokedex: 4 families x 4 types. Owned cards fill with the family colour +
-- quality; empty slots are dark silhouettes so you see the shape of what's missing.
-- Only "Czlonek" is reachable today — the other rows are the roadmap, on purpose.
local latestCards = {}
local journalScreen: ScreenGui? = nil
local cellById = {} :: { [string]: any }

-- Family colours double as clay tones, and some (Popiol 58,54,50) are near-black —
-- unreadable as text / fill on the dark panel. Lift low-luminance colours toward
-- white so every family header and owned card stays legible.
local function readable(c: Color3): Color3
	local lum = 0.299 * c.R + 0.587 * c.G + 0.114 * c.B
	if lum < 0.4 then
		return c:Lerp(Color3.new(1, 1, 1), (0.4 - lum) / 0.4 * 0.75)
	end
	return c
end

local function buildJournal()
	journalScreen = Instance.new("ScreenGui")
	journalScreen.Name = "DziennikKolekcja"
	journalScreen.ResetOnSpawn = false
	journalScreen.IgnoreGuiInset = true
	journalScreen.DisplayOrder = 10
	journalScreen.Enabled = false
	journalScreen.Parent = player:WaitForChild("PlayerGui")

	local dim = Instance.new("Frame")
	dim.Size = UDim2.fromScale(1, 1)
	dim.BackgroundColor3 = Color3.new(0, 0, 0)
	dim.BackgroundTransparency = 0.35
	dim.BorderSizePixel = 0
	dim.Parent = journalScreen

	local panel = Instance.new("Frame")
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.fromScale(0.5, 0.5)
	panel.Size = UDim2.fromOffset(650, 470)
	panel.BackgroundColor3 = Color3.fromRGB(18, 18, 20)
	panel.BackgroundTransparency = 0.05
	panel.BorderSizePixel = 0
	panel.Parent = journalScreen
	local pc = Instance.new("UICorner")
	pc.CornerRadius = UDim.new(0, 10)
	pc.Parent = panel

	local title = Instance.new("TextLabel")
	title.BackgroundTransparency = 1
	title.Position = UDim2.fromOffset(0, 14)
	title.Size = UDim2.new(1, 0, 0, 30)
	title.Font = Enum.Font.GothamBold
	title.TextSize = 22
	title.TextColor3 = Color3.new(1, 1, 1)
	title.Text = "DZIENNIK"
	title.Parent = panel

	local families = JournalConfig.families
	local types = JournalConfig.types
	local cellW, cellH, gap = 132, 82, 10
	local gridX, gridY = 56, 92

	for ci, fam in ipairs(families) do
		local h = Instance.new("TextLabel")
		h.BackgroundTransparency = 1
		h.Position = UDim2.fromOffset(gridX + (ci - 1) * (cellW + gap), gridY - 26)
		h.Size = UDim2.fromOffset(cellW, 22)
		h.Font = Enum.Font.GothamMedium
		h.TextSize = 15
		h.TextColor3 = readable(fam.color)
		h.Text = fam.display
		h.Parent = panel
	end

	for ri, t in ipairs(types) do
		local rl = Instance.new("TextLabel")
		rl.BackgroundTransparency = 1
		rl.Position = UDim2.fromOffset(4, gridY + (ri - 1) * (cellH + gap))
		rl.Size = UDim2.fromOffset(48, cellH)
		rl.Font = Enum.Font.Gotham
		rl.TextSize = 11
		rl.TextColor3 = Color3.fromRGB(160, 160, 160)
		rl.TextWrapped = true
		rl.Text = t.display
		rl.Parent = panel

		for ci, fam in ipairs(families) do
			local id = JournalConfig.cardId(fam.key, t.key)
			local cell = Instance.new("Frame")
			cell.Position = UDim2.fromOffset(gridX + (ci - 1) * (cellW + gap), gridY + (ri - 1) * (cellH + gap))
			cell.Size = UDim2.fromOffset(cellW, cellH)
			cell.BackgroundColor3 = Color3.fromRGB(40, 40, 44)
			cell.BackgroundTransparency = 0.5
			cell.BorderSizePixel = 0
			cell.Parent = panel
			local cc = Instance.new("UICorner")
			cc.CornerRadius = UDim.new(0, 6)
			cc.Parent = cell

			local nm = Instance.new("TextLabel")
			nm.BackgroundTransparency = 1
			nm.Size = UDim2.new(1, -8, 0, 20)
			nm.Position = UDim2.fromOffset(6, 6)
			nm.Font = Enum.Font.GothamMedium
			nm.TextSize = 13
			nm.TextXAlignment = Enum.TextXAlignment.Left
			nm.TextColor3 = Color3.fromRGB(110, 110, 110)
			nm.Text = t.display
			nm.Parent = cell

			local ql = Instance.new("TextLabel")
			ql.BackgroundTransparency = 1
			ql.Size = UDim2.new(1, -8, 0, 18)
			ql.Position = UDim2.new(0, 6, 1, -22)
			ql.Font = Enum.Font.Gotham
			ql.TextSize = 12
			ql.TextXAlignment = Enum.TextXAlignment.Left
			ql.TextColor3 = Color3.fromRGB(200, 200, 200)
			ql.Text = ""
			ql.Parent = cell

			cellById[id] = { frame = cell, name = nm, quality = ql, family = fam }
		end
	end

	local hint = Instance.new("TextLabel")
	hint.BackgroundTransparency = 1
	hint.AnchorPoint = Vector2.new(0.5, 1)
	hint.Position = UDim2.new(0.5, 0, 1, -10)
	hint.Size = UDim2.fromOffset(400, 20)
	hint.Font = Enum.Font.Gotham
	hint.TextSize = 13
	hint.TextColor3 = Color3.fromRGB(150, 150, 150)
	hint.Text = "J - zamknij"
	hint.Parent = panel
end

local function refreshJournal()
	for id, cell in pairs(cellById) do
		local owned = latestCards[id]
		if owned then
			cell.frame.BackgroundColor3 = readable(cell.family.color)
			cell.frame.BackgroundTransparency = 0.1
			cell.name.TextColor3 = Color3.new(1, 1, 1)
			local q = JournalConfig.quality[owned.q]
			local suffix = (owned.n and owned.n > 1) and ("  x" .. tostring(owned.n)) or ""
			cell.quality.Text = (q and q.display or "") .. suffix
			cell.quality.TextColor3 = Color3.new(1, 1, 1)
		else
			cell.frame.BackgroundColor3 = Color3.fromRGB(40, 40, 44)
			cell.frame.BackgroundTransparency = 0.5
			cell.name.TextColor3 = Color3.fromRGB(110, 110, 110)
			cell.quality.Text = ""
		end
	end
end

toggleJournal = function()
	if not journalScreen then
		buildJournal()
		refreshJournal()
	end
	journalScreen.Enabled = not journalScreen.Enabled
end

journalData.OnClientEvent:Connect(function(cards)
	latestCards = cards or {}
	if journalScreen then
		refreshJournal()
	end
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
			-- (default name/health billboards are killed server-side in PigmentService)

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

-- ==================== beaty otwarcia: watcher (trzesienie + oddech) ====================
-- FABULA §4: zza choinki patrzy kanibal -> "ekran sie trzesie, slychac jego oddech".
-- Serwer (NarrativeService) mowi kiedy zaczac/skonczyc; klient robi TYLKO efekt.
local narrativeBeat = ReplicatedStorage:WaitForChild("NarrativeBeat")
local watching = false
local shakeT = 0

local breath = Instance.new("Sound")
breath.Name = "WatcherBreath"
breath.SoundId = "" -- PLACEHOLDER: oddech (Creator Store auth-locked) — Andreas wstawi rbxassetid
breath.Looped = true
breath.Volume = 0.7
breath.Parent = gui

RunService:BindToRenderStep("WatcherShake", Enum.RenderPriority.Camera.Value + 1, function(dt)
	if not watching then
		return
	end
	shakeT += dt
	local cam = workspace.CurrentCamera
	-- drzenie ze strachu: drobne, nieregularne (noise), pod kamera (po jej update)
	local amp = math.rad(0.55)
	local rx = (math.noise(shakeT * 6.0, 0.0)) * amp * 1.6 + math.sin(shakeT * 15.0) * amp * 0.4
	local ry = (math.noise(0.0, shakeT * 6.0)) * amp * 1.6 + math.cos(shakeT * 13.0) * amp * 0.4
	cam.CFrame = cam.CFrame * CFrame.Angles(rx, ry, 0)
end)

narrativeBeat.OnClientEvent:Connect(function(info)
	if info.kind == "watcher" then
		watching = true
		shakeT = 0
		if breath.SoundId ~= "" then
			breath:Play()
		end
	elseif info.kind == "watcher_gone" then
		watching = false
		if breath.IsPlaying then
			breath:Stop()
		end
	elseif info.kind == "subtitle" then
		toast(info.text or "", Color3.new(1, 1, 1))
	end
end)

-- ==================== zadania kierunkowe (TaskService) ====================
-- FABULA §6: task "idz za dzwiekiem" + wskaznik kierunku. STEROWANIE (moze byc widoczne):
-- tekst zadania u gory + beacon-waypoint na celu (widoczny przez teren = kierunek).
local taskUpdate = ReplicatedStorage:WaitForChild("TaskUpdate")
local taskUI = {} -- [id] = { text, anchor }

local taskText = Instance.new("TextLabel")
taskText.Name = "TaskText"
taskText.BackgroundTransparency = 1
taskText.AnchorPoint = Vector2.new(0.5, 0)
taskText.Position = UDim2.new(0.5, 0, 0, 20)
taskText.Size = UDim2.fromOffset(560, 26)
taskText.Font = Enum.Font.GothamMedium
taskText.TextSize = 18
taskText.TextColor3 = Color3.fromRGB(238, 224, 176)
taskText.TextStrokeTransparency = 0.5
taskText.Text = ""
taskText.Parent = gui

local function refreshTaskText()
	for _, t in pairs(taskUI) do
		taskText.Text = "Zadanie: " .. t.text
		return
	end
	taskText.Text = ""
end

local function makeBeacon(targetPos: Vector3): Part
	local anchor = Instance.new("Part")
	anchor.Name = "TaskBeacon"
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.Transparency = 1
	anchor.Size = Vector3.one
	anchor.CFrame = CFrame.new(targetPos + Vector3.new(0, 6, 0))
	anchor.Parent = workspace
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(26, 26)
	bb.AlwaysOnTop = true -- kierunek: widoczny przez teren/drzewa (to STEROWANIE)
	bb.MaxDistance = 1200
	bb.Adornee = anchor
	bb.Parent = anchor
	local dotf = Instance.new("Frame")
	dotf.Size = UDim2.fromScale(1, 1)
	dotf.AnchorPoint = Vector2.new(0.5, 0.5)
	dotf.Position = UDim2.fromScale(0.5, 0.5)
	dotf.BackgroundColor3 = Color3.fromRGB(238, 224, 176)
	dotf.BackgroundTransparency = 0.1
	dotf.BorderSizePixel = 0
	local uc = Instance.new("UICorner")
	uc.CornerRadius = UDim.new(1, 0)
	uc.Parent = dotf
	dotf.Parent = bb
	return anchor
end

taskUpdate.OnClientEvent:Connect(function(info)
	if info.action == "assign" then
		local anchor = nil
		if info.targetPos then
			anchor = makeBeacon(info.targetPos)
		end
		taskUI[info.id] = { text = info.text, anchor = anchor }
		refreshTaskText()
	elseif info.action == "complete" then
		local t = taskUI[info.id]
		if t then
			if t.anchor then
				t.anchor:Destroy()
			end
			taskUI[info.id] = nil
		end
		refreshTaskText()
		toast("zadanie wykonane", Color3.fromRGB(150, 220, 150))
	end
end)

print("[Client] booted (Aparat=Tool, LPM=zdjecie, Shift=bieg, E=uzyj, J=dziennik)")
