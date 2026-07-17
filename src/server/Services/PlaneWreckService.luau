--!strict
-- PlaneWreckService — the OTHER wreck, at the expedition camp. This one is COLD.
-- The expedition came before you and never left; their plane has been in the forest
-- long enough that the trees grew up around it and vines took the fuselage. No smoke,
-- no fire, no sparks — the difference from the fresh helicopter is the whole story,
-- and it has to read from 50 studs without a single label.

local Workspace = game:GetService("Workspace")
local ServerStorage = game:GetService("ServerStorage")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local PlaneWreckService = ServiceRegistry.register({ Name = "PlaneWreckService" })

-- belly landing, gear collapsed: barely any pitch, a little yaw, tipped on one side.
local YAW = 0.06
local ROLL = -0.15

local function terrainY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 300, z), Vector3.new(0, -600, 0), rp)
	return hit and hit.Position.Y or 38
end

local function place(template: Instance, cf: CFrame, folder: Instance, collide: boolean): BasePart
	local p = template:Clone() :: BasePart
	p:PivotTo(cf)
	p.Anchored = true
	p.CanCollide = collide
	p.Parent = folder
	return p
end

-- a "Podnies" prompt that, for now, only prints (pickup isn't built yet)
local function addPickup(part: BasePart, label: string)
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Podnies"
	prompt.ObjectText = label
	prompt.HoldDuration = 0.6
	prompt.MaxActivationDistance = 8
	prompt.RequiresLineOfSight = false
	prompt.Parent = part
	prompt.Triggered:Connect(function(player)
		print(string.format("[PlaneWreck] %s probuje podniesc: %s (podnoszenie jeszcze nie istnieje)", player.Name, label))
	end)
end

function PlaneWreckService:Start()
	local MarkerService = ServiceRegistry.get("MarkerService")
	local T = ServerStorage:FindFirstChild("PlaneTemplates")
	local F = ServerStorage:FindFirstChild("ForestTemplates")
	if not (T and F) then
		warn("[PlaneWreckService] brak PlaneTemplates lub ForestTemplates — wgraj kity")
		return
	end
	local camp = MarkerService:GetOne("Expedition_Camp_01")
	if not camp then
		warn("[PlaneWreckService] brak Expedition_Camp_01")
		return
	end

	local old = Workspace:FindFirstChild("PlaneWreck")
	if old then
		old:Destroy()
	end

	local cx, cz = camp.Position.X, camp.Position.Z
	local gy = terrainY(cx, cz)
	local baseCF = CFrame.new(Vector3.new(cx, gy, cz))
		* CFrame.Angles(ROLL, YAW, 0)
		* CFrame.Angles(math.rad(90), 0, 0) -- upright fix: FBX meshes import lying on their back

	local folder = Instance.new("Folder")
	folder.Name = "PlaneWreck"
	folder.Parent = Workspace

	-- 5a: assemble the airframe. Fuselage/stripe/glass/prop at the shared origin; ONE
	-- wing in place, the OTHER torn off and speared into the ground 12 studs away.
	local COLLIDE = { Plane_Hull = true, Plane_Wing = true }
	local hull: BasePart? = nil
	for _, part in ipairs(T:GetChildren()) do
		if part:IsA("BasePart") and part.Name:match("^Plane_") and part.Name ~= "Plane_Vines" then
			local pl = place(part, baseCF, folder, COLLIDE[part.Name] == true)
			if part.Name == "Plane_Hull" then
				hull = pl
			end
		end
	end
	-- the broken-off wing: torn off to the side (wingspan is world Z after the fix),
	-- speared into the dirt at an angle
	local wingTmpl = T:FindFirstChild("Plane_Wing")
	if wingTmpl and wingTmpl:IsA("BasePart") then
		local wx2, wz2 = cx, cz - 12
		local wcf = CFrame.new(Vector3.new(wx2, terrainY(wx2, wz2), wz2))
			* CFrame.Angles(0.6, YAW + 0.9, 0) -- pitched up out of the ground
			* CFrame.Angles(math.rad(90), 0, 0) -- upright fix
		place(wingTmpl, wcf, folder, false)
	end

	-- 5b: the forest eating it. Vines hang off the fuselage; ferns crowd around and on
	-- it; a couple of small spruces have grown up right against the wreck (AFTER it).
	local nVine = 0
	local vineTmpl = T:FindFirstChild("Plane_Vines")
	if hull and vineTmpl and vineTmpl:IsA("BasePart") then
		local h = hull :: BasePart
		for i = 1, 7 do
			local along = (i / 8 - 0.5) * (h.Size.X * 0.85) -- spread along the fuselage length
			local sideSign = (i % 2 == 0) and 1 or -1 -- alternate the two sides
			local anchor = h.CFrame * CFrame.new(along, h.Size.Y * 0.35, sideSign * h.Size.Z * 0.42)
			local cf = CFrame.new(anchor.Position)
				* CFrame.Angles(0, math.random() * math.pi * 2, 0)
				* CFrame.Angles(math.rad(-90), 0, 0) -- hang DOWN the fuselage side (mesh drapes -Y)
			place(vineTmpl, cf, folder, false)
			nVine += 1
		end
	end

	local ferns = { F:FindFirstChild("Fern_01") }
	local nFern = 0
	for _ = 1, 30 do
		local a = math.random() * math.pi * 2
		local r = 2 + math.random() * 18 -- r 2..20, some right under/against the wreck
		local px, pz = cx + math.cos(a) * r, cz + math.sin(a) * r
		local fern = ferns[1]
		if fern and fern:IsA("BasePart") then
			local scale = 0.85 + math.random() * 0.4
			local clone = fern:Clone() :: BasePart
			clone.Size = fern.Size * scale
			clone:PivotTo(CFrame.new(px, terrainY(px, pz), pz) * CFrame.Angles(0, math.random() * math.pi * 2, 0))
			clone.Anchored = true
			clone.CanCollide = false
			CollectionService:AddTag(clone, "Forest_Fern")
			clone.Parent = folder
			nFern += 1
		end
	end

	-- small spruces grown up against the wreck (tagged Forest_Tree — they count)
	local spruces = { F:FindFirstChild("Spruce_Small_01"), F:FindFirstChild("Spruce_Small_02") }
	local nTree = 0
	for i = 1, 3 do
		local tmpl = spruces[(i % 2) + 1]
		if tmpl and tmpl:IsA("BasePart") then
			local a = math.rad(40 + i * 100)
			local r = 8 + math.random() * 8
			local px, pz = cx + math.cos(a) * r, cz + math.sin(a) * r
			local clone = tmpl:Clone() :: BasePart
			clone:PivotTo(CFrame.new(px, terrainY(px, pz), pz) * CFrame.Angles(0, math.random() * math.pi * 2, 0))
			clone.Anchored = true
			CollectionService:AddTag(clone, "Forest_Tree")
			clone.Parent = folder
			nTree += 1
		end
	end

	-- 5c: the expedition's things. Journal + camera on their markers; the rest scattered
	-- around the camp. All carry a "Podnies" prompt (print-only until pickup exists).
	local function dropItem(itemName: string, pos: Vector3, label: string)
		local tmpl = T:FindFirstChild(itemName)
		if not (tmpl and tmpl:IsA("BasePart")) then
			return
		end
		local part = place(tmpl, CFrame.new(Vector3.new(pos.X, terrainY(pos.X, pos.Z), pos.Z))
			* CFrame.Angles(0, math.random() * math.pi * 2, 0), folder, false)
		addPickup(part, label)
	end

	local jm = MarkerService:GetOne("Expedition_Journal_01")
	local cm = MarkerService:GetOne("Expedition_Camera_01")
	if jm then
		dropItem("Item_Journal", jm.Position, "Dziennik")
	end
	if cm then
		dropItem("Item_Camera", cm.Position, "Aparat")
	end
	-- flashlight / book / map scattered within r=6 of the camp
	local scatterItems = { { "Item_Flashlight", "Latarka" }, { "Item_Book", "Ksiazka" }, { "Item_Map", "Mapa" } }
	for _, it in ipairs(scatterItems) do
		local a = math.random() * math.pi * 2
		local r = 2 + math.random() * 4
		dropItem(it[1], Vector3.new(cx + math.cos(a) * r, gy, cz + math.sin(a) * r), it[2])
	end

	-- 5d: NO smoke, NO fire, NO sparks, NO light. This wreck is cold.

	print(string.format(
		"[PlaneWreckService] samolot @(%.0f, %.1f, %.0f) | skrzydlo urwane 12 studs | pnacza %d, paprocie %d, swierki %d | przedmioty na markerach + rozrzut",
		cx, gy, cz, nVine, nFern, nTree
	))
end

return PlaneWreckService
