--!strict
-- PlantIndexService — indeks roslin (filar 1 zwyciestwa). STUB (noc 01.08): tylko
-- rejestracja. Docelowo: skanowanie okazu przez mini-laboratorium (stacja E) ->
-- ProgressionService:RecordPlant(player, plantId). Katalog: ProgressionCatalog.PLANTS.
-- Zaleznosci: ProgressionService, InventoryService (mini-lab), Persistence (posrednio).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local PlantIndexService = ServiceRegistry.register({ Name = "PlantIndexService" })

function PlantIndexService:Start()
	-- TODO: stacje/roslinne okazy w swiecie -> skan -> ProgressionService:RecordPlant
end

return PlantIndexService
