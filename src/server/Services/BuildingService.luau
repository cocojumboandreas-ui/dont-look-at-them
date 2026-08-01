--!strict
-- BuildingService — stawianie/rozbiorka budowli gracza; siatka i kolizje; TRWALE miedzy
-- sesjami (rdzen modelu B). STUB (noc 01.08). Docelowo: placement (podglad, obrot, snap),
-- walidacja miejsca, zapis budowli w namespace "buildings", odtworzenie przy ladowaniu.
-- UWAGA architektoniczna: budowle to duzy zapis — schema Persistence musi je uniesc od
-- poczatku. Zaleznosci: InventoryService, CraftingService, PersistenceService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local BuildingService = ServiceRegistry.register({ Name = "BuildingService" })

function BuildingService:Start()
	-- TODO: placement/rozbiorka + zapis/odtworzenie budowli z namespace "buildings"
end

return BuildingService
