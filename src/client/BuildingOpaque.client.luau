--!strict
-- FirstPersonLock + BuildingOpaque — gra TYLKO w 1. osobie + meshe obozow NIE
-- przeswietlaja sie (kamera nakłada LocalTransparencyModifier na czesci blisko/
-- zaslaniajace; tu zerujemy to co klatke dla czesci z tagiem "NoFade" — drzewa,
-- korony, luki, budynki). Lista cache'owana (bez alokacji GetTagged co klatke).

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")

local plr = Players.LocalPlayer
local TAG = "NoFade"

-- 1. OSOBA
local function lock()
	plr.CameraMode = Enum.CameraMode.LockFirstPerson
end
lock()
plr.CharacterAdded:Connect(lock)

-- cache tagowanych czesci (aktualizowany na add/remove — bez GetTagged co klatke)
local parts = {}
local function rebuild()
	table.clear(parts)
	for _, p in ipairs(CollectionService:GetTagged(TAG)) do
		if p:IsA("BasePart") then
			parts[#parts + 1] = p
		end
	end
end
rebuild()
CollectionService:GetInstanceAddedSignal(TAG):Connect(rebuild)
CollectionService:GetInstanceRemovedSignal(TAG):Connect(rebuild)

RunService:BindToRenderStep("BuildingOpaque", Enum.RenderPriority.Camera.Value + 1, function()
	for i = 1, #parts do
		local p = parts[i]
		if p.LocalTransparencyModifier ~= 0 then
			p.LocalTransparencyModifier = 0
		end
	end
end)
