--!strict
-- ItemService — definicje przedmiotow (katalog: nazwa, typ, ikona, czy Tool czy stacja)
-- + spawn jako Tool/obiekt w swiecie. STUB (noc 01.08). AparatService jest juz konkretna
-- instancja tego wzorca (aparat jako Tool). Mini-lab i komputer solarny = STACJE (interakcja
-- E, jak PigmentStation), nie Tool. Docelowo: ItemCatalog (config-dane) + spawn/give.
-- Zaleznosci: InventoryService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local ItemService = ServiceRegistry.register({ Name = "ItemService" })

function ItemService:Start()
	-- TODO: rejestr definicji z ItemCatalog + Give/Spawn
end

return ItemService
