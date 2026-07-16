--!strict
-- Client — first person lock + one key. Nothing else. The client sends NO look
-- direction and NO target; pressing E just says "I shoot". The server decides.
-- First person is a SAFETY fundament: character yaws with the camera, and the
-- server reads the (server-replicated) character yaw as the gaze direction.

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local player = Players.LocalPlayer
player.CameraMode = Enum.CameraMode.LockFirstPerson

local takePhoto = ReplicatedStorage:WaitForChild("TakePhoto")
local setSprint = ReplicatedStorage:WaitForChild("SetSprint")

UserInputService.InputBegan:Connect(function(input, gameProcessed)
	if gameProcessed then
		return
	end
	if input.KeyCode == Enum.KeyCode.E then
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

-- Journal — four lines that surface like a thought, not a UI. Once per session.
local JOURNAL = {
	"Nie jedza z glodu. Jedza, zeby pamietac.",
	"Ubierz sie w ich gline, a spojrza przez ciebie.",
	"Ale nie patrz im w oczy. Dla nich to to samo, co ugryzc.",
	"Ja spojrzalem.",
}
local readJournal = ReplicatedStorage:WaitForChild("ReadJournal")
local journalShown = false

local function fade(label, from, to, secs)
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

	local gui = Instance.new("ScreenGui")
	gui.Name = "Dziennik"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.Parent = player:WaitForChild("PlayerGui")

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
		lbl.TextStrokeTransparency = 0.6 -- faint, for legibility over sky/sand
		lbl.Text = text
		lbl.Parent = gui
		labels[i] = lbl
	end

	task.spawn(function()
		for _, lbl in ipairs(labels) do
			fade(lbl, 1, 0, 0.5) -- appear
			task.wait(2)
		end
		task.wait(6) -- linger
		for _, lbl in ipairs(labels) do
			task.spawn(function()
				fade(lbl, 0, 1, 1)
			end)
		end
		task.wait(1.1)
		gui:Destroy()
	end)
end)

print("[Client] booted (E = zdjecie, first person locked)")
