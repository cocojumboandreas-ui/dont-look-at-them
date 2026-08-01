--!strict
-- IntroService — sekwencja otwarcia zakotwiczona w CHATCE na plazy startowej (NE).
-- FABULA §2-3: opuszczona, zniszczona chatka; oparty o jej sciane zabity badacz; przy
-- nim dziennik (= tutorial), aparat, kabel do ladowania, karta SD. Dziennik niesie
-- zasady (klient pokazuje 4 linie po ReadJournal). "Nie ma tutoriala z HUD-em. Jest
-- notatka trupa."
--
-- Geometria (Workspace.Chatka + ZmarlyBadacz + Rekwizyty) jest STATYCZNA (jak obozy);
-- ten serwis tylko: (1) wycina polane lasu wokol chatki, (2) wiesza prompt "Przeczytaj
-- dziennik" na Rekwizyty.Dziennik -> RemoteEvent ReadJournal (raz na sesje na gracza).
--
-- HISTORIA: wczesniej budowal wlasnego trupa przy markerze Extraction (poludnie). Po
-- konsolidacji otwarcia na NE (decyzja Andreasa) trup+rekwizyty sa recznie w swiecie,
-- a marker Extraction poszedl pod heli — wiec ten serwis NIE buduje juz trupa.

local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local IntroService = ServiceRegistry.register({ Name = "IntroService" })
IntroService._read = {} :: { [Player]: boolean }

function IntroService:Init()
	local remote = ReplicatedStorage:FindFirstChild("ReadJournal")
	if not remote then
		remote = Instance.new("RemoteEvent")
		remote.Name = "ReadJournal"
		remote.Parent = ReplicatedStorage
	end
	self._remote = remote
end

function IntroService:Start()
	-- (1) polana lasu wokol chatki — otwarcie ma byc czyste, bez drzew na chatce/sciezce
	local chatka = Workspace:FindFirstChild("Chatka")
	if chatka then
		local c = chatka:GetPivot().Position
		local Forest = ServiceRegistry.get("ForestService")
		if Forest then
			Forest:AddClearing(Vector3.new(c.X, 0, c.Z), 45, 40)
		end
	else
		warn("[IntroService] brak Workspace.Chatka — polana otwarcia nie wycieta")
	end

	-- (2) prompt "Przeczytaj dziennik" na dzienniku badacza
	local props = Workspace:FindFirstChild("Rekwizyty")
	local dziennik = props and props:FindFirstChild("Dziennik")
	if not (dziennik and dziennik:IsA("BasePart")) then
		warn("[IntroService] brak Rekwizyty.Dziennik — prompt dziennika nie stanie (zapisz plac?)")
		return
	end

	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Przeczytaj dziennik"
	prompt.ObjectText = "Dziennik badacza"
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 8
	prompt.RequiresLineOfSight = false
	prompt.Parent = dziennik
	local Narrative = ServiceRegistry.get("NarrativeService")
	prompt.Triggered:Connect(function(player)
		if self._read[player] then
			return
		end
		self._read[player] = true
		self._remote:FireClient(player)
		-- dziennik uruchamia sekwencje beatow otwarcia (watcher zza choinki -> ...)
		if Narrative then
			Narrative:BeatJournalRead(player)
		end
	end)

	Players.PlayerRemoving:Connect(function(player)
		self._read[player] = nil
	end)

	print("[IntroService] chatka: dziennik badacza gotowy (prompt -> ReadJournal), polana wyciete")
end

return IntroService
