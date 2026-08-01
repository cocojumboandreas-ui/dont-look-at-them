--!strict
-- JournalService — the PERSISTENT collection (doc #3: the journal survives death,
-- survives the run, survives everything). Per-player card table backed by a
-- DataStore. The session buffer (SessionService) holds a run's cards; banking at
-- the wreck calls :Commit, which merges them in and saves. Getting caught never
-- touches this — only the un-banked buffer is lost.
--
-- Storage shape (DataStore value):
--   { cards = { [cardId] = { q = bestQuality, n = count, firstAt = t, lastAt = t } } }
--
-- Degrades gracefully: if DataStore is unavailable (Studio API access off, or a
-- transient error), we keep an in-memory journal for the session and warn — the
-- loop still works, it just won't persist until API access is on.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DataStoreService = game:GetService("DataStoreService")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local JournalService = ServiceRegistry.register({ Name = "JournalService" })

local STORE_NAME = "Journal_v1"
local KEY_PREFIX = "player_"
local AUTOSAVE_EVERY = 120 -- seconds

-- [player] = { cards = { [id] = {q,n,firstAt,lastAt} } }
JournalService._cache = {} :: { [Player]: any }
JournalService._apiOk = true -- flips false the first time a DataStore call errors

local function emptyJournal(): any
	return { cards = {} }
end

function JournalService:_key(player: Player): string
	return KEY_PREFIX .. tostring(player.UserId)
end

function JournalService:_ensureRemote(name: string): RemoteEvent
	local r = ReplicatedStorage:FindFirstChild(name)
	if not r then
		r = Instance.new("RemoteEvent")
		r.Name = name
		r.Parent = ReplicatedStorage
	end
	return r :: RemoteEvent
end

-- push the whole card table to one client (UI redraws from it)
function JournalService:_push(player: Player)
	local j = self._cache[player]
	if j and self._dataRemote then
		self._dataRemote:FireClient(player, j.cards)
	end
end

function JournalService:_load(player: Player)
	local journal = emptyJournal()
	if self._store and self._apiOk then
		local ok, data = pcall(function()
			return self._store:GetAsync(self:_key(player))
		end)
		if ok then
			if type(data) == "table" and type(data.cards) == "table" then
				journal = data
			end
		else
			self._apiOk = false
			warn("[JournalService] DataStore niedostepny (API off?) — dziennik tylko w pamieci: " .. tostring(data))
		end
	end
	self._cache[player] = journal
	self:_push(player)
end

function JournalService:_save(player: Player)
	local j = self._cache[player]
	if not (j and self._store and self._apiOk) then
		return
	end
	local ok, err = pcall(function()
		self._store:SetAsync(self:_key(player), j)
	end)
	if not ok then
		self._apiOk = false
		warn("[JournalService] zapis nieudany (dziennik zostaje w pamieci): " .. tostring(err))
	end
end

-- Merge a run's buffer of card entries into the persistent journal.
-- entry = { cardId, family, cardType, quality, angle, at }
-- Returns a summary list of what landed: { {id, family, cardType, quality, isNew, upgraded}, ... }
function JournalService:Commit(player: Player, entries: { any }): { any }
	local j = self._cache[player]
	if not j then
		j = emptyJournal()
		self._cache[player] = j
	end
	local now = os.time()
	local summary = {}
	for _, e in entries do
		local id = e.cardId
		if id then
			local card = j.cards[id]
			local isNew = card == nil
			local upgraded = false
			if isNew then
				card = { q = e.quality or 1, n = 0, firstAt = now, lastAt = now }
				j.cards[id] = card
			end
			if (e.quality or 1) > card.q then
				card.q = e.quality
				upgraded = true
			end
			card.n += 1
			card.lastAt = now
			table.insert(summary, {
				id = id,
				family = e.family,
				cardType = e.cardType,
				quality = card.q,
				isNew = isNew,
				upgraded = upgraded,
			})
		end
	end
	self:_save(player)
	self:_push(player)
	return summary
end

-- Read-only accessor (UI seeding, tests).
function JournalService:Get(player: Player): any
	return self._cache[player]
end

function JournalService:Init()
	self._dataRemote = self:_ensureRemote("JournalData")
	local ok, store = pcall(function()
		return DataStoreService:GetDataStore(STORE_NAME)
	end)
	if ok then
		self._store = store
	else
		self._apiOk = false
		warn("[JournalService] GetDataStore nieudane — tryb pamieciowy: " .. tostring(store))
	end
end

function JournalService:Start()
	for _, p in Players:GetPlayers() do
		task.spawn(function()
			self:_load(p)
		end)
	end
	Players.PlayerAdded:Connect(function(p)
		self:_load(p)
	end)
	Players.PlayerRemoving:Connect(function(p)
		self:_save(p)
		self._cache[p] = nil
	end)

	-- periodic autosave for everyone online
	task.spawn(function()
		while true do
			task.wait(AUTOSAVE_EVERY)
			for _, p in Players:GetPlayers() do
				self:_save(p)
			end
		end
	end)

	-- last-ditch save on shutdown
	game:BindToClose(function()
		for _, p in Players:GetPlayers() do
			self:_save(p)
		end
	end)

	print("[JournalService] gotowy (DataStore=" .. tostring(self._apiOk) .. ")")
end

return JournalService
