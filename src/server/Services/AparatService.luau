--!strict
-- AparatService — the camera as a held Tool. You take it out, hold it, and LMB
-- (Tool.Activated, server-side — zero client trust for the trigger) is the shutter.
-- A shot only counts while the Aparat is equipped: to photograph you must first
-- commit to holding the camera instead of running. CameraService owns the actual
-- validation; this service is only the gear + the trigger wiring.

local Players = game:GetService("Players")
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local AparatService = ServiceRegistry.register({ Name = "AparatService" })

-- Build the Handle: reuse the expedition camera mesh if it shipped in the kit,
-- else a plain dark block. Either way it's a proper Tool Handle.
local function buildHandle(): BasePart
	local kitCam = ServerStorage:FindFirstChild("PlaneTemplates")
	local mesh = kitCam and kitCam:FindFirstChild("Item_Camera")
	if mesh and mesh:IsA("MeshPart") then
		local h = mesh:Clone()
		h.Name = "Handle"
		h.Anchored = false
		h.CanCollide = false
		h.Massless = true
		h.Size = Vector3.new(1, 0.7, 0.6)
		return h
	end
	local h = Instance.new("Part")
	h.Name = "Handle"
	h.Size = Vector3.new(1, 0.7, 0.6)
	h.Color = Color3.fromRGB(28, 28, 30)
	h.Material = Enum.Material.Metal
	h.CanCollide = false
	h.Massless = true
	return h
end

function AparatService:_buildTemplate(): Tool
	local tool = Instance.new("Tool")
	tool.Name = "Aparat"
	tool.ToolTip = "Aparat — LPM robi zdjecie"
	tool.RequiresHandle = true
	tool.CanBeDropped = false
	buildHandle().Parent = tool
	return tool
end

function AparatService:_give(player: Player)
	local backpack = player:FindFirstChildOfClass("Backpack")
	if not backpack then
		return
	end
	if backpack:FindFirstChild("Aparat") then
		return -- already has one this life
	end
	local tool = self._template:Clone()
	tool.Activated:Connect(function()
		-- shutter: the server validates the whole shot. Guard the player is alive.
		if player.Character then
			self._camera:_shoot(player)
		end
	end)
	tool.Parent = backpack
end

function AparatService:Start()
	self._camera = ServiceRegistry.get("CameraService")
	self._template = self:_buildTemplate()

	local function onPlayer(player: Player)
		if player.Character then
			self:_give(player)
		end
		player.CharacterAdded:Connect(function()
			-- Backpack is rebuilt each spawn; wait a beat then hand over a fresh Aparat.
			task.defer(function()
				self:_give(player)
			end)
		end)
	end

	for _, p in Players:GetPlayers() do
		onPlayer(p)
	end
	Players.PlayerAdded:Connect(onPlayer)

	print("[AparatService] gotowy (Aparat = Tool w plecaku, LPM = migawka)")
end

return AparatService
