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

UserInputService.InputBegan:Connect(function(input, gameProcessed)
	if gameProcessed then
		return
	end
	if input.KeyCode == Enum.KeyCode.E then
		takePhoto:FireServer()
	end
end)

print("[Client] booted (E = zdjecie, first person locked)")
