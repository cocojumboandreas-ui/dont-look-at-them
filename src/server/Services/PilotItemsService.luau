--!strict
-- PilotItemsService — odzysk rzeczy pilota: kluczyki + krotkofalowka (filar 4 zwyciestwa
-- i warunek ekstrakcji). STUB (noc 01.08). Docelowo: kanibal zabral sprzet pilota (FABULA
-- §7); podniesienie z ciala/kanibala -> InventoryService + ProgressionService:RecordPilotItem.
-- Gdy oba zebrane i warunek zwyciestwa spelniony -> ExtractionService odblokowuje odlot.
-- Zaleznosci: InventoryService, ProgressionService, ExtractionService, World/Markery.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local PilotItemsService = ServiceRegistry.register({ Name = "PilotItemsService" })

function PilotItemsService:Start()
	-- TODO: pickup kluczykow/krotkofalowki -> RecordPilotItem
end

return PilotItemsService
