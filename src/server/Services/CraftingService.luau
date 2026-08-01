--!strict
-- CraftingService — receptury (odkrywane ze skrzyn w swiecie) -> przetwarzanie surowcow
-- w narzedzia i czesci budowli. STUB (noc 01.08). Docelowo: RecipeCatalog (config-dane),
-- odkrywanie receptur (namespace "recipes"), craft = zjada surowce, daje przedmiot.
-- Zaleznosci: InventoryService, ResourceService, WorldService (skrzynie), Persistence.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local CraftingService = ServiceRegistry.register({ Name = "CraftingService" })

function CraftingService:Start()
	-- TODO: odkrywanie receptur + craft ze sprawdzeniem surowcow
end

return CraftingService
