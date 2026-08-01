--!strict
-- NarrativeService — orkiestruje SKRYPTOWANE beaty otwarcia (FABULA §4-7) jako maszyna
-- stanow per gracz. Beaty postepuja przez wyzwalacze (dziennik, dojscie do miejsca),
-- NIE przez czas. Dziennik trupa (IntroService) zawiadamia ten serwis.
--
-- BEAT 1 WATCHER (§4): zza choinki patrzy kanibal, ekran drzy + oddech, znika przy podejsciu.
-- BEAT 2 ZWROT (§5): watcher znika -> pilot (staly NPC) znika; podejscie do heli
--   -> "Pilota nie ma. W helikopterze brak kluczykow."
-- BEAT 3 KRZYK (§6): krzyk z glebi (3D) + zadanie "idz za dzwiekiem" + waypoint na scenie.
-- BEAT 4 FINAL (§7): przy ciele martwego pilota stoi kanibal-scavenger; "Rzuc kamien" ->
--   plaszy sie i ucieka w glab; "Przeszukaj" cialo -> kluczyki i krotkofalowka ZABRANE
--   (kanibal je ma) -> STALE zadanie "odzyskaj rzeczy pilota". Otwarcie sie konczy: gracz
--   wie, co robic, i nikt mu tego nie powiedzial wprost.
--
-- `NarrativeBeat` -> klient: {kind="watcher"|"watcher_gone"|"subtitle", text}. Zadania: TaskService.
-- UWAGA co-op: NPC/scena to WSPOLNE obiekty (opening = solo-tutorial; lobby odlozone, FABULA).

local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local PigmentConfig = require(ReplicatedStorage.Shared.Content.PigmentConfig)

local NarrativeService = ServiceRegistry.register({ Name = "NarrativeService" })

NarrativeService._beat = {} :: { [Player]: string }
NarrativeService._watchers = {} :: { [Player]: Instance }
NarrativeService._pilot = nil :: Instance?
NarrativeService._scene = nil :: Instance?

local WATCH_DELAY = 4.0
local WATCH_DIST = 16
local WATCH_TIMEOUT = 40
local HELI_NEAR = 22
local RETURN_TO_SCREAM = 2.5
local PILOT_SCENE_X, PILOT_SCENE_Z = 1450, 1710
local FLEE_DIR = Vector3.new(-0.4, 0, -0.9).Unit -- w glab, od plazy

local function groundY(x: number, z: number): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { Workspace.Terrain }
	rp.IgnoreWater = true
	local hit = Workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), rp)
	return hit and hit.Position.Y or 36
end

local function part(name, size, color, cf, parent, mat): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.Color = color
	p.Material = mat or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.CanCollide = false
	p.CFrame = cf
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function buildFigure(name: string, pos: Vector3, faceTarget: Vector3, torso: Color3, legs: Color3): Model
	local base = CFrame.lookAt(pos, Vector3.new(faceTarget.X, pos.Y, faceTarget.Z))
	local model = Instance.new("Model")
	model.Name = name
	local skin = PigmentConfig.COLOR_SKIN
	part("LowerTorso", Vector3.new(2, 0.9, 1), legs, base * CFrame.new(0, 2.9, 0), model)
	part("UpperTorso", Vector3.new(2, 1.4, 1), torso, base * CFrame.new(0, 3.95, 0), model)
	part("Head", Vector3.new(1.2, 1.2, 1.2), skin, base * CFrame.new(0, 5.1, 0.05), model)
	part("LeftUpperArm", Vector3.new(0.85, 1.9, 0.85), torso, base * CFrame.new(-1.4, 3.6, 0), model)
	part("RightUpperArm", Vector3.new(0.85, 1.9, 0.85), torso, base * CFrame.new(1.4, 3.6, 0), model)
	part("LeftUpperLeg", Vector3.new(0.9, 1.9, 0.9), legs, base * CFrame.new(-0.5, 1.55, 0), model)
	part("RightUpperLeg", Vector3.new(0.9, 1.9, 0.9), legs, base * CFrame.new(0.5, 1.55, 0), model)
	return model
end

-- cialo lezace na plecach (martwy pilot)
local function buildLyingBody(name: string, pos: Vector3, torso: Color3, legs: Color3): Model
	local base = CFrame.new(pos) * CFrame.Angles(-math.pi / 2, 0, 0)
	local model = Instance.new("Model")
	model.Name = name
	local skin = PigmentConfig.COLOR_SKIN
	part("LowerTorso", Vector3.new(2, 0.9, 1), legs, base * CFrame.new(0, -0.5, 0), model)
	part("UpperTorso", Vector3.new(2, 1.4, 1), torso, base * CFrame.new(0, 0.7, 0), model)
	part("Head", Vector3.new(1.2, 1.2, 1.2), skin, base * CFrame.new(0, 1.85, 0.1), model)
	part("LeftUpperArm", Vector3.new(0.85, 1.9, 0.85), torso, base * CFrame.new(-1.45, 0.5, 0), model)
	part("RightUpperArm", Vector3.new(0.85, 1.9, 0.85), torso, base * CFrame.new(1.45, 0.5, 0), model)
	part("LeftUpperLeg", Vector3.new(0.9, 1.9, 0.9), legs, base * CFrame.new(-0.5, -2.0, 0), model)
	part("RightUpperLeg", Vector3.new(0.9, 1.9, 0.9), legs, base * CFrame.new(0.5, -2.0, 0), model)
	return model
end

local function buildWatcher(pos: Vector3, faceTarget: Vector3): Model
	local model = buildFigure("Watcher", pos, faceTarget, PigmentConfig.COLOR_POPIOL, PigmentConfig.COLOR_SKIN)
	local base = CFrame.lookAt(pos, Vector3.new(faceTarget.X, pos.Y, faceTarget.Z))
	part("Spruce_Trunk", Vector3.new(1.2, 6, 1.2), Color3.fromRGB(70, 52, 38), base * CFrame.new(0.9, 3, 0.8), model, Enum.Material.Wood)
	part("Spruce_Cone", Vector3.new(6, 9, 6), Color3.fromRGB(34, 58, 40), base * CFrame.new(0.9, 8, 0.8), model)
	model.Parent = Workspace
	return model
end

function NarrativeService:_heliPos(): Vector3?
	local heli = Workspace:FindFirstChild("Heli_Body")
	return heli and heli:GetPivot().Position or nil
end

function NarrativeService:_buildPilot()
	local heli = self:_heliPos()
	if not heli then
		warn("[NarrativeService] brak Heli_Body — pilot nie stanie")
		return
	end
	local spot = Vector3.new(heli.X + 11, 0, heli.Z - 5)
	spot = Vector3.new(spot.X, groundY(spot.X, spot.Z) + 0.1, spot.Z)
	local pilot = buildFigure("Pilot", spot, heli + Vector3.new(30, 0, 0), Color3.fromRGB(40, 58, 92), Color3.fromRGB(30, 32, 38))
	local head = pilot:FindFirstChild("Head") :: BasePart?
	if head then
		part("Cap", Vector3.new(1.35, 0.35, 1.35), Color3.fromRGB(24, 30, 46), head.CFrame * CFrame.new(0, 0.75, 0), pilot)
		part("CapBrim", Vector3.new(1.35, 0.12, 0.7), Color3.fromRGB(24, 30, 46), head.CFrame * CFrame.new(0, 0.6, -0.85), pilot)
	end
	pilot.Parent = Workspace
	self._pilot = pilot
end

function NarrativeService:_clearPilot()
	if self._pilot then
		self._pilot:Destroy()
		self._pilot = nil
	end
end

function NarrativeService:_subtitle(player: Player, text: string)
	self._beatRemote:FireClient(player, { kind = "subtitle", text = text })
end

function NarrativeService:_clearWatcher(player: Player)
	local w = self._watchers[player]
	if w then
		w:Destroy()
		self._watchers[player] = nil
	end
end

function NarrativeService:_screamAt(pos: Vector3)
	local src = Instance.new("Part")
	src.Name = "ScreamSource"
	src.Anchored = true
	src.CanCollide = false
	src.Transparency = 1
	src.Size = Vector3.one
	src.CFrame = CFrame.new(pos)
	src.Parent = Workspace
	local s = Instance.new("Sound")
	s.Name = "Scream"
	s.SoundId = "" -- PLACEHOLDER: krzyk (Creator Store auth-locked) — Andreas wstawi rbxassetid
	s.Volume = 1
	s.RollOffMinDistance = 20
	s.RollOffMaxDistance = 320
	s.Parent = src
	if s.SoundId ~= "" then
		s:Play()
	end
	Debris:AddItem(src, 6)
end

function NarrativeService:_startScreamBeat(player: Player)
	self._beat[player] = "scream"
	local y = groundY(PILOT_SCENE_X, PILOT_SCENE_Z)
	self:_screamAt(Vector3.new(PILOT_SCENE_X, y + 3, PILOT_SCENE_Z))
	self:_subtitle(player, "Krzyk. Ktos tam jest.")
	local Tasks = self._tasks
	if Tasks then
		Tasks:AssignTask(player, {
			id = "follow_sound",
			text = "idz za dzwiekiem",
			targetPos = Vector3.new(PILOT_SCENE_X, y, PILOT_SCENE_Z),
			radius = 18,
			onComplete = function()
				self:_onReachedScene(player)
			end,
		})
	end
end

-- BEAT 4: scena martwego pilota + kanibal-scavenger + kamien + przeszukanie
function NarrativeService:_buildPilotScene()
	if self._scene then
		return
	end
	local y = groundY(PILOT_SCENE_X, PILOT_SCENE_Z)
	local center = Vector3.new(PILOT_SCENE_X, y, PILOT_SCENE_Z)
	local scene = Instance.new("Model")
	scene.Name = "PilotScene"

	-- martwy pilot (lezacy), z czapka obok
	local body = buildLyingBody("MartwyPilot", center + Vector3.new(0, 1.0, 0), Color3.fromRGB(40, 58, 92), Color3.fromRGB(30, 32, 38))
	body.Parent = scene
	part("BloodPool", Vector3.new(3, 0.05, 2.4), Color3.fromRGB(92, 12, 10), CFrame.new(center + Vector3.new(0, 0.06, 0)), scene)
	part("Cap", Vector3.new(1.35, 0.35, 1.35), Color3.fromRGB(24, 30, 46), CFrame.new(center + Vector3.new(1.6, 0.3, -0.4)) * CFrame.Angles(0.2, 0.5, 0.1), scene)

	-- kanibal-scavenger stoi nad cialem, pochylony
	local cannPos = center + Vector3.new(2.6, 0, 0.6)
	cannPos = Vector3.new(cannPos.X, groundY(cannPos.X, cannPos.Z), cannPos.Z)
	local cannibal = buildFigure("Scavenger", cannPos, center, PigmentConfig.COLOR_POPIOL, PigmentConfig.COLOR_SKIN)
	-- pochyl tors nad cialem (obraca caly model lekko do przodu)
	cannibal:PivotTo(cannibal:GetPivot() * CFrame.Angles(math.rad(18), 0, 0))
	cannibal.Parent = scene

	-- kamien do rzucenia (przy sciezce podejscia)
	local rockPos = center + Vector3.new(-2, 0, 5)
	rockPos = Vector3.new(rockPos.X, groundY(rockPos.X, rockPos.Z) + 0.6, rockPos.Z)
	local rock = part("Kamien", Vector3.new(2, 1.4, 1.8), Color3.fromRGB(96, 92, 86), CFrame.new(rockPos), scene, Enum.Material.Slate)
	local throwPrompt = Instance.new("ProximityPrompt")
	throwPrompt.Name = "ThrowPrompt"
	throwPrompt.ActionText = "Rzuc kamien"
	throwPrompt.ObjectText = "Kamien"
	throwPrompt.HoldDuration = 0
	throwPrompt.MaxActivationDistance = 12
	throwPrompt.RequiresLineOfSight = false
	throwPrompt.Parent = rock

	scene.Parent = Workspace
	self._scene = scene

	throwPrompt.Triggered:Connect(function(player)
		self:_throwStone(player, cannibal, center)
		throwPrompt.Enabled = false
	end)
end

function NarrativeService:_fleeCannibal(cannibal: Model)
	task.spawn(function()
		local dir = Vector3.new(FLEE_DIR.X, 0, FLEE_DIR.Z)
		for _ = 1, 22 do
			if not cannibal.Parent then
				return
			end
			local cf = cannibal:GetPivot()
			local nx, nz = cf.Position.X + dir.X * 2.6, cf.Position.Z + dir.Z * 2.6
			cannibal:PivotTo(CFrame.new(nx, groundY(nx, nz) + 2.9, nz) * (cf - cf.Position))
			task.wait(0.05)
		end
		cannibal:Destroy()
	end)
end

function NarrativeService:_throwStone(player: Player, cannibal: Model, center: Vector3)
	self:_subtitle(player, "Rzucasz kamien. Kanibal plaszy sie i ucieka w glab.")
	self:_fleeCannibal(cannibal)

	-- po ucieczce: prompt "Przeszukaj" na ciele
	task.delay(1.0, function()
		local scene = self._scene
		local body = scene and scene:FindFirstChild("MartwyPilot")
		local torso = body and body:FindFirstChild("UpperTorso") :: BasePart?
		if not torso then
			return
		end
		local search = Instance.new("ProximityPrompt")
		search.Name = "SearchPrompt"
		search.ActionText = "Przeszukaj"
		search.ObjectText = "Pilot"
		search.HoldDuration = 0.6
		search.MaxActivationDistance = 9
		search.RequiresLineOfSight = false
		search.Parent = torso
		search.Triggered:Connect(function(p)
			self:_searchPilot(p)
			search.Enabled = false
		end)
	end)
end

function NarrativeService:_searchPilot(player: Player)
	self._beat[player] = "opening_done"
	self:_subtitle(player, "Kluczyki i krotkofalowka — zabrane. Kanibal je ma.")
	local Tasks = self._tasks
	if Tasks then
		-- STALE zadanie glowne: bez targetu, domkna je PilotItemsService/Progression pozniej
		Tasks:AssignTask(player, {
			id = "recover_pilot_gear",
			text = "odzyskaj rzeczy pilota (kluczyki + krotkofalowka)",
		})
	end
end

function NarrativeService:_onReachedScene(player: Player)
	self._beat[player] = "pilot_scene"
	self:_buildPilotScene()
	self:_subtitle(player, "Pilot. Martwy. Stoi przy nim jeden z nich.")
end

function NarrativeService:_startReturnBeat(player: Player)
	self._beat[player] = "return"
	self:_clearPilot()
	task.spawn(function()
		while self._beat[player] == "return" do
			local c = player.Character
			local h = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
			local heli = self:_heliPos()
			if h and heli and (Vector3.new(h.Position.X, heli.Y, h.Position.Z) - heli).Magnitude < HELI_NEAR then
				self._beat[player] = "return_done"
				self:_subtitle(player, "Pilota nie ma. W helikopterze brak kluczykow.")
				task.wait(RETURN_TO_SCREAM)
				self:_startScreamBeat(player)
				break
			end
			task.wait(0.25)
		end
	end)
end

function NarrativeService:BeatJournalRead(player: Player)
	if self._beat[player] then
		return
	end
	self._beat[player] = "watcher_pending"

	task.delay(WATCH_DELAY, function()
		local char = player.Character
		local hrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not hrp then
			return
		end
		local pp = hrp.Position
		local spot = Vector3.new(pp.X + 13, 0, pp.Z - 20)
		spot = Vector3.new(spot.X, groundY(spot.X, spot.Z), spot.Z)
		local watcher = buildWatcher(spot, pp)
		self._watchers[player] = watcher
		self._beat[player] = "watcher"
		self._beatRemote:FireClient(player, { kind = "watcher" })

		local t0 = os.clock()
		task.spawn(function()
			while self._watchers[player] == watcher do
				local c = player.Character
				local h = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
				if not h then
					break
				end
				local head = watcher:FindFirstChild("Head") :: BasePart?
				if head and (head.Position - h.Position).Magnitude < WATCH_DIST then
					break
				end
				if os.clock() - t0 > WATCH_TIMEOUT then
					break
				end
				task.wait(0.2)
			end
			self:_clearWatcher(player)
			self._beatRemote:FireClient(player, { kind = "watcher_gone" })
			self:_startReturnBeat(player)
		end)
	end)
end

function NarrativeService:Init()
	local r = ReplicatedStorage:FindFirstChild("NarrativeBeat")
	if not r then
		r = Instance.new("RemoteEvent")
		r.Name = "NarrativeBeat"
		r.Parent = ReplicatedStorage
	end
	self._beatRemote = r
end

function NarrativeService:Start()
	self._tasks = ServiceRegistry.get("TaskService")
	self:_buildPilot()
	Players.PlayerRemoving:Connect(function(player)
		self:_clearWatcher(player)
		self._beat[player] = nil
	end)
	print("[NarrativeService] gotowy (beaty 1-4: watcher / zwrot / krzyk / final)")
end

return NarrativeService
