--!strict
-- InventoryService — model danych ekwipunku gracza (co ma, sloty, hotbar) + trwalosc.
-- STUB (noc 01.08). Ekwipunek startowy (FABULA): komputer solarny, mini-lab, latarka,
-- narzedzia, siekiera, spiwor, podrecznik; zdobywane: aparat, dziennik, karta SD, kabel,
-- kluczyki, krotkofalowka. Docelowo: dodaj/usun/przenies przedmiot; zapis w namespace
-- "inventory". Zaleznosci: PersistenceService, ItemService (definicje).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local InventoryService = ServiceRegistry.register({ Name = "InventoryService" })

function InventoryService:Start()
	-- TODO: Persistence:Namespace(player,"inventory",...) + Add/Remove/Move
end

return InventoryService
