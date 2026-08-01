--!strict
-- ForestService — the server half of the "light world" architecture. The forest is
-- client-rendered data, so the SERVER has no trees — but server raycasts (gaze LOS,
-- photo LOS) still need a forest where it matters. This service:
--   1. owns the CLEARINGS registry (camps punch holes in the forest; clients read
--      them from a JSON attribute on ReplicatedStorage.ForestData),
--   2. builds invisible proxy trunks around each cannibal's home (PROXY_RADIUS) so
--      LOS is blocked by "trees" exactly where gaze gameplay happens. Elsewhere the
--      forest is pure visuals and the server doesn't pay for it.

local Workspace = game:GetService("Workspace")
local HttpService = game:GetService("HttpService")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local PerfConfig = require(ReplicatedStorage.Shared.Content.PerfConfig)

local ForestService = ServiceRegistry.register({ Name = "ForestService" })

-- ============================ clearings ============================
-- _clearings lives from Init so camp services can AddClearing during their Start
-- regardless of Start order.
function ForestService:Init()
	self._clearings = {} :: { { x: number, z: number, r: number, rFern: number } }
	self._proxyChunks = {} :: { [string]: boolean }
	self._data = require(ReplicatedStorage.ForestData.index)
	self._fernId = table.find(self._data.TYPES, "Fern_01")
end

function ForestService:_publishClearings()
	ReplicatedStorage.ForestData:SetAttribute("Clearings", HttpService:JSONEncode(self._clearings))
end

-- A camp clears trees within r and ferns within rFern of center.
function ForestService:AddClearing(center: Vector3, r: number, rFern: number?)
	table.insert(self._clearings, { x = center.X, z = center.Z, r = r, rFern = rFern or r })
	self:_publishClearings()
end

function ForestService:_inClearing(x: number, z: number, isFern: boolean): boolean
	for _, c in self._clearings do
		local rr = isFern and c.rFern or c.r
		local dx, dz = x - c.x, z - c.z
		if dx * dx + dz * dz < rr * rr then
			return true
		end
	end
	return false
end

-- ============================ LOS proxies ============================
-- Invisible, anchored, CanQuery trunks. Half the canopy width: a cone mesh blocked
-- less than its bbox, a bare trunk would block less than the mesh — half-width is
-- the middle ground. Ferns don't occlude.
function ForestService:_buildProxyChunk(key: string)
	if self._proxyChunks[key] then
		return
	end
	self._proxyChunks[key] = true
	local arr = self._data.chunks[key]
	if not arr then
		return
	end
	local kit = ReplicatedStorage.Assets.Kit
	local folder = self._proxyFolder
	for i = 1, #arr, self._data.STRIDE do
		local typeId = arr[i]
		if typeId ~= self._fernId then
			local x, y, z = arr[i + 1] / 10, arr[i + 2] / 10, arr[i + 3] / 10
			if not self:_inClearing(x, z, false) then
				local tSize = (kit[self._data.TYPES[typeId]] :: BasePart).Size
				local s = arr[i + 7] / 100
				local p = Instance.new("Part")
				p.Name = "P"
				p.Size = Vector3.new(tSize.X * s * 0.5, tSize.Y * s, tSize.Z * s * 0.5)
				p.CFrame = CFrame.new(x, y, z) * CFrame.fromEulerAnglesYXZ(
					math.rad(arr[i + 5]), math.rad(arr[i + 4]), math.rad(arr[i + 6]))
				p.Transparency = 1
				p.Anchored = true
				p.CanCollide = true -- cannibals collide with the forest near home
				p.CanQuery = true -- gaze/photo raycasts hit it
				p.CanTouch = false
				p.CastShadow = false
				p.Parent = folder
			end
		end
	end
end

function ForestService:_sweep()
	local CHUNK = self._data.CHUNK
	local R = PerfConfig.PROXY_RADIUS
	for _, npc in CollectionService:GetTagged("Cannibal") do
		local home = npc:GetAttribute("HomeCF")
		local pos = typeof(home) == "CFrame" and home.Position
			or (npc.PrimaryPart and npc.PrimaryPart.Position)
		if pos then
			for cx = math.floor((pos.X - R) / CHUNK), math.floor((pos.X + R) / CHUNK) do
				for cz = math.floor((pos.Z - R) / CHUNK), math.floor((pos.Z + R) / CHUNK) do
					self:_buildProxyChunk(cx .. "_" .. cz)
				end
			end
		end
	end
end

function ForestService:Start()
	local folder = Instance.new("Folder")
	folder.Name = "ForestProxy"
	folder.Parent = Workspace
	self._proxyFolder = folder

	self:_publishClearings() -- camps may have registered during their Start already

	task.spawn(function()
		while true do
			self:_sweep()
			task.wait(PerfConfig.PROXY_REFRESH)
		end
	end)

	task.defer(function()
		task.wait(3) -- let camps finish
		local n = 0
		for _ in self._proxyChunks do
			n += 1
		end
		print(string.format(
			"[ForestService] polan: %d | proxy-chunki: %d (pnie LOS tylko przy kanibalach)",
			#self._clearings, n
		))
	end)
end

return ForestService
