--!strict
-- ProgressionService — JEDNO miejsce prawdy o warunku zwyciestwa (model B). Agreguje
-- 4 filary z ProgressionCatalog: indeks roslin, 12 typow kanibali, 6 akcji, rzeczy
-- pilota. Inne serwisy WOLAJA Record*(); ten liczy postep i mowi, czy jest komplet.
-- Bez UI — udostepnia GetProgress()/IsComplete() i drukuje kamienie milowe.
--
-- Trwalosc: przez PersistenceService, namespace "progression". Walidacja kluczy z
-- katalogu — nieznany klucz jest odrzucany, zeby zle dane nie nadmuchaly postepu.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)
local Catalog = require(ReplicatedStorage.Shared.Content.ProgressionCatalog)

local ProgressionService = ServiceRegistry.register({ Name = "ProgressionService" })

-- zbiory dozwolonych kluczy (walidacja O(1))
local PLANT_SET: { [string]: boolean } = {}
for _, id in Catalog.PLANTS do
	PLANT_SET[id] = true
end
local ACTION_SET: { [string]: boolean } = {}
for _, a in Catalog.ACTIONS do
	ACTION_SET[a.key] = true
end
local TYPE_SET: { [string]: boolean } = {}
for _, k in Catalog.allTypeKeys() do
	TYPE_SET[k] = true
end
local PILOT_SET: { [string]: boolean } = {}
for _, i in Catalog.PILOT_ITEMS do
	PILOT_SET[i] = true
end

local function defaults(): any
	return { plants = {}, types = {}, actions = {}, pilot = {} }
end

local function countKeys(t: { [string]: boolean }): number
	local n = 0
	for _, v in t do
		if v then
			n += 1
		end
	end
	return n
end

function ProgressionService:_ns(player: Player): any?
	local Persistence = self._persistence
	if not Persistence or not Persistence:IsReady(player) then
		return nil
	end
	return Persistence:Namespace(player, "progression", defaults)
end

-- zwraca true jesli TO byl nowy wpis (pierwsze odhaczenie)
function ProgressionService:_mark(player: Player, bucket: string, key: string, allowed: { [string]: boolean }): boolean
	if not allowed[key] then
		warn(`[ProgressionService] odrzucony nieznany klucz {bucket}="{key}"`)
		return false
	end
	local ns = self:_ns(player)
	if not ns then
		return false
	end
	if ns[bucket][key] then
		return false
	end
	ns[bucket][key] = true
	if self._persistence then
		self._persistence:Save(player)
	end
	self:_report(player)
	return true
end

-- === API dla innych serwisow ===
function ProgressionService:RecordPlant(player: Player, plantId: string): boolean
	return self:_mark(player, "plants", plantId, PLANT_SET)
end

function ProgressionService:RecordTypePhoto(player: Player, family: string, category: string): boolean
	return self:_mark(player, "types", Catalog.typeKey(family, category), TYPE_SET)
end

function ProgressionService:RecordAction(player: Player, actionKey: string): boolean
	return self:_mark(player, "actions", actionKey, ACTION_SET)
end

function ProgressionService:RecordPilotItem(player: Player, itemKey: string): boolean
	return self:_mark(player, "pilot", itemKey, PILOT_SET)
end

-- === Raport ===
function ProgressionService:GetProgress(player: Player): any?
	local ns = self:_ns(player)
	if not ns then
		return nil
	end
	local pillars = {
		plants = { have = countKeys(ns.plants), total = #Catalog.PLANTS },
		types = { have = countKeys(ns.types), total = #Catalog.allTypeKeys() },
		actions = { have = countKeys(ns.actions), total = #Catalog.ACTIONS },
		pilot = { have = countKeys(ns.pilot), total = #Catalog.PILOT_ITEMS },
	}
	local complete = pillars.plants.have >= pillars.plants.total
		and pillars.types.have >= pillars.types.total
		and pillars.actions.have >= pillars.actions.total
		and pillars.pilot.have >= pillars.pilot.total
	pillars.complete = complete
	return pillars
end

function ProgressionService:IsComplete(player: Player): boolean
	local p = self:GetProgress(player)
	return p ~= nil and p.complete == true
end

function ProgressionService:_report(player: Player)
	local p = self:GetProgress(player)
	if not p then
		return
	end
	print(string.format(
		"[Progression] %s | rosliny %d/%d | typy %d/%d | akcje %d/%d | pilot %d/%d%s",
		player.Name,
		p.plants.have, p.plants.total,
		p.types.have, p.types.total,
		p.actions.have, p.actions.total,
		p.pilot.have, p.pilot.total,
		p.complete and "  >>> KOMPLET — WARUNEK ZWYCIESTWA SPELNIONY" or ""
	))
end

function ProgressionService:Start()
	self._persistence = ServiceRegistry.get("PersistenceService")
	print(string.format(
		"[ProgressionService] gotowy | cel: rosliny %d, typy %d, akcje %d, pilot %d",
		#Catalog.PLANTS, #Catalog.allTypeKeys(), #Catalog.ACTIONS, #Catalog.PILOT_ITEMS
	))
end

return ProgressionService
