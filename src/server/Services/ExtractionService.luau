--!strict
-- ExtractionService — helikopter to META, nie wrak (FABULA: "helikopter to punkt
-- ekstrakcji"). Rename + przepisanie HeliWreckService, ktory bledny koncepcyjnie
-- traktowal heli jako rozbity, dymiacy wrak. Kanon: przyleciales nim, jest SPRAWNY,
-- stoi na plazy startowej, brakuje kluczykow (zabral je kanibal). Odlot = koniec gry,
-- odblokowany po spelnieniu warunku zwyciestwa (ProgressionService: 4 filary, w tym
-- rzeczy pilota = kluczyki + krotkofalowka).
--
-- Serwis NIE buduje geometrii — uzywa ISTNIEJACEGO, recznie zbudowanego, sprawnego
-- heli `Workspace.Heli_Body` na plazy startowej (NE, przy SpawnLocation). Wiesza na nim:
--   1) prompt banku "Zapisz zdjecia" -> SessionService:Bank (zachowane z poprzednika),
--   2) bramke ekstrakcji "Odlec z wyspy" -> jesli warunek zwyciestwa spelniony -> odlot.
--
-- Sekwencja ODLOTU (cutscena/koniec) = decyzja projektowa Andreasa (ARCHITEKT §9);
-- tu placeholder (print + remote), zeby STRUKTURA bramki dzialala teraz, a odlot
-- dorobic swiadomie. Wyretyrowany zostal osierocony crashed-heli build na poludniu.

local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local ExtractionService = ServiceRegistry.register({ Name = "ExtractionService" })

local function ensureRemote(name: string): RemoteEvent
	local r = ReplicatedStorage:FindFirstChild(name)
	if not r then
		r = Instance.new("RemoteEvent")
		r.Name = name
		r.Parent = ReplicatedStorage
	end
	return r :: RemoteEvent
end

-- Solidny part heli do zawieszenia promptow (kadlub = MeshPart "Heli_Body" w modelu).
local function heliAnchor(heli: Model): BasePart?
	local hull = heli:FindFirstChild("Heli_Body")
	if hull and hull:IsA("BasePart") then
		return hull
	end
	-- fallback: pierwszy lepszy BasePart
	for _, d in ipairs(heli:GetDescendants()) do
		if d:IsA("BasePart") then
			return d
		end
	end
	return nil
end

-- Co jeszcze brakuje do odlotu (czytelny opis dla feedbacku).
function ExtractionService:_missing(player: Player): string
	local Progression = self._progression
	local p = Progression and Progression:GetProgress(player)
	if not p then
		return "profil jeszcze sie laduje"
	end
	local parts = {}
	if p.pilot.have < p.pilot.total then
		table.insert(parts, string.format("rzeczy pilota %d/%d (kluczyki+krotkofalowka)", p.pilot.have, p.pilot.total))
	end
	if p.plants.have < p.plants.total then
		table.insert(parts, string.format("rosliny %d/%d", p.plants.have, p.plants.total))
	end
	if p.types.have < p.types.total then
		table.insert(parts, string.format("typy kanibali %d/%d", p.types.have, p.types.total))
	end
	if p.actions.have < p.actions.total then
		table.insert(parts, string.format("akcje %d/%d", p.actions.have, p.actions.total))
	end
	return #parts > 0 and table.concat(parts, ", ") or "gotowe"
end

function ExtractionService:_tryExtract(player: Player)
	local Progression = self._progression
	if Progression and Progression:IsComplete(player) then
		-- PLACEHOLDER odlotu. Prawdziwa sekwencja (cutscena, teleport, ekran konca) =
		-- decyzja Andreasa (ARCHITEKT §9, patrz DO_DECYZJI). Tu tylko sygnal + druk.
		print(string.format("[Extraction] %s — WARUNEK ZWYCIESTWA SPELNIONY -> odlot (placeholder)", player.Name))
		self._readyRemote:FireClient(player)
	else
		local missing = self:_missing(player)
		print(string.format("[Extraction] %s — odlot zablokowany, brakuje: %s", player.Name, missing))
		self._deniedRemote:FireClient(player, missing)
	end
end

function ExtractionService:Start()
	self._session = ServiceRegistry.get("SessionService")
	self._progression = ServiceRegistry.get("ProgressionService")
	self._readyRemote = ensureRemote("ExtractionReady") -- odlot odblokowany
	self._deniedRemote = ensureRemote("ExtractionDenied") -- (player, missingText)

	-- sprzatnij stare buildy poprzednika (gdyby zostaly z sesji HeliWreckService)
	for _, n in ipairs({ "Wrak", "HeliWreck" }) do
		local old = Workspace:FindFirstChild(n)
		if old then
			old:Destroy()
		end
	end

	local heli = Workspace:FindFirstChild("Heli_Body")
	if not (heli and heli:IsA("Model")) then
		warn("[ExtractionService] brak Workspace.Heli_Body na plazy startowej — bramka ekstrakcji nie stanie")
		return
	end
	local anchor = heliAnchor(heli :: Model)
	if not anchor then
		warn("[ExtractionService] Heli_Body bez BasePart — nie moge zawiesic promptow")
		return
	end

	-- 1) bank zdjec przy heli (zachowane z poprzednika)
	local bank = Instance.new("ProximityPrompt")
	bank.Name = "BankPrompt"
	bank.ActionText = "Zapisz zdjecia"
	bank.HoldDuration = 1.5
	bank.MaxActivationDistance = 16
	bank.RequiresLineOfSight = false
	bank.Parent = anchor
	bank.Triggered:Connect(function(player)
		self._session:Bank(player)
	end)

	-- 2) bramka ekstrakcji (warunek zwyciestwa -> odlot)
	local exit = Instance.new("ProximityPrompt")
	exit.Name = "ExtractionPrompt"
	exit.ActionText = "Odlec z wyspy"
	exit.ObjectText = "Helikopter"
	exit.HoldDuration = 3.0
	exit.MaxActivationDistance = 16
	exit.RequiresLineOfSight = false
	exit.KeyboardKeyCode = Enum.KeyCode.F -- osobny klawisz od banku (E), by sie nie gryzly
	exit.Parent = anchor
	exit.Triggered:Connect(function(player)
		self:_tryExtract(player)
	end)

	local c = heli:GetPivot().Position
	print(string.format("[ExtractionService] sprawny heli @ (%.0f,%.0f,%.0f) | bank + bramka ekstrakcji (warunek zwyciestwa)", c.X, c.Y, c.Z))
end

return ExtractionService
