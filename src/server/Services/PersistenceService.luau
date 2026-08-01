--!strict
-- PersistenceService — trwalosc profilu gracza pod MODEL B (swiat i budowle zostaja
-- miedzy sesjami). Jedno miejsce ladowania/zapisu; kazdy serwis stanowy trzyma swoje
-- dane pod wlasnym NAMESPACE w profilu (profile.data.progression, .inventory,
-- .buildings, .journal, ...).
--
-- Backend: **ProfileStore** (loleris) — session-locking miedzy serwerami. To zamyka
-- dziure surowego DataStore z poprzedniej wersji: dwa serwery ladujace ten sam profil
-- nie nadpisza sie juz (utrata swiata gracza). ProfileStore sam robi auto-save, retry,
-- kolejkowanie i mock-DataStore w Studio bez API — wiec ten serwis jest CIENSZY niz
-- wersja na surowym DataStore.
--
-- API PUBLICZNE BEZ ZMIAN (IsReady/GetData/Namespace/Save) — ProgressionService i przyszli
-- konsumenci nie wiedza, ze backend sie zmienil.
--
-- Degradacja: jesli modul ProfileStore nie jest wgrany (ServerScriptService.ServerPackages),
-- serwis spada do profilu TYLKO W PAMIECI sesji + warn — gra dziala, po prostu nie utrwala.
-- (ProfileStore i tak sam degraduje do mock-DataStore gdy Studio API off.)

local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local PersistenceService = ServiceRegistry.register({ Name = "PersistenceService" })

local STORE_NAME = "PlayerProfile_v1" -- format ProfileStore (inny niz stary surowy DataStore)
local PROFILE_TEMPLATE = {} -- namespace'y dokladane leniwie przez :Namespace; Reconcile no-op

-- [player] = profile ProfileStore, ALBO { Data = {...} } (fallback pamieciowy)
PersistenceService._profiles = {} :: { [Player]: any }
PersistenceService._store = nil :: any
PersistenceService._usingProfileStore = false

local function tryRequireProfileStore(): any?
	local pkgs = ServerScriptService:FindFirstChild("ServerPackages")
	local mod = pkgs and pkgs:FindFirstChild("ProfileStore")
	if not mod then
		return nil
	end
	local ok, ps = pcall(require, mod)
	if ok then
		return ps
	end
	warn("[PersistenceService] require ProfileStore nieudany: " .. tostring(ps))
	return nil
end

function PersistenceService:Init()
	local ProfileStore = tryRequireProfileStore()
	if ProfileStore then
		local ok, store = pcall(function()
			return ProfileStore.New(STORE_NAME, PROFILE_TEMPLATE)
		end)
		if ok then
			self._store = store
			self._usingProfileStore = true
		else
			warn("[PersistenceService] ProfileStore.New nieudane — tryb pamieciowy: " .. tostring(store))
		end
	else
		warn("[PersistenceService] brak modulu ProfileStore (ServerScriptService.ServerPackages) — tryb pamieciowy")
	end
end

function PersistenceService:_load(player: Player)
	-- fallback pamieciowy
	if not self._usingProfileStore then
		self._profiles[player] = { Data = {} }
		return
	end

	local profile = self._store:StartSessionAsync(`player_{player.UserId}`, {
		Cancel = function()
			return player.Parent ~= Players -- porzuc jesli gracz zdazyl wyjsc
		end,
	})

	if profile == nil then
		-- nie udalo sie zamknac sesji (inny serwer trzyma / anulowane) — kick, niech wroci
		if player.Parent == Players then
			player:Kick("Nie udalo sie zaladowac profilu — wejdz ponownie.")
		end
		return
	end

	profile:AddUserId(player.UserId)
	profile:Reconcile()
	profile.OnSessionEnd:Connect(function()
		self._profiles[player] = nil
		if player.Parent == Players then
			player:Kick("Sesja profilu przejeta przez inny serwer — wejdz ponownie.")
		end
	end)

	if player.Parent == Players then
		self._profiles[player] = profile
	else
		profile:EndSession() -- gracz wyszedl w trakcie ladowania
	end
end

function PersistenceService:_release(player: Player)
	local profile = self._profiles[player]
	self._profiles[player] = nil
	if profile and self._usingProfileStore then
		profile:EndSession()
	end
end

-- === API dla serwisow (BEZ ZMIAN wzgledem wersji na surowym DataStore) ===

-- Profil zaladowany?
function PersistenceService:IsReady(player: Player): boolean
	return self._profiles[player] ~= nil
end

-- Caly worek danych (mutowalny). Serwisy pisza do swoich namespace'ow; ProfileStore
-- zapisze to auto-save'em albo przy EndSession.
function PersistenceService:GetData(player: Player): any?
	local p = self._profiles[player]
	return p and p.Data or nil
end

-- Pobierz (i zainicjuj z domyslnych) namespace serwisu.
function PersistenceService:Namespace(player: Player, key: string, defaultFactory: () -> any): any?
	local data = self:GetData(player)
	if not data then
		return nil
	end
	if data[key] == nil then
		data[key] = defaultFactory()
	end
	return data[key]
end

-- Wymus zapis (np. po istotnej zmianie stanu). ProfileStore i tak auto-save'uje;
-- to daje natychmiastowy zapis. W trybie pamieciowym no-op.
function PersistenceService:Save(player: Player)
	local profile = self._profiles[player]
	if profile and self._usingProfileStore then
		profile:Save()
	end
end

function PersistenceService:Start()
	for _, p in Players:GetPlayers() do
		task.spawn(function()
			self:_load(p)
		end)
	end
	Players.PlayerAdded:Connect(function(p)
		self:_load(p)
	end)
	Players.PlayerRemoving:Connect(function(p)
		self:_release(p)
	end)
	-- ProfileStore obsluguje BindToClose sam (czeka na EndSession wszystkich sesji).

	print(string.format(
		"[PersistenceService] gotowy (backend=%s)",
		self._usingProfileStore and "ProfileStore/session-lock" or "pamiec (brak ProfileStore)"
	))
end

return PersistenceService
