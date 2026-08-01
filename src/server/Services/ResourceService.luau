--!strict
-- ResourceService — pozyskiwanie surowcow: scinanie drzew (siekiera) i wydobycie kamienia
-- (kilof). STUB (noc 01.08). Docelowo: wezly surowcow (drzewa lasu / skaly) -> uderzenia ->
-- surowiec do InventoryService; respawn wezlow; stan w namespace "resources".
-- UWAGA: drzewa to las renderowany klientowo (ForestData/ForestClient) — scinalne wezly
-- to OSOBNA warstwa kolizyjna, nie te instancje. Zaleznosci: InventoryService, ForestService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local ResourceService = ServiceRegistry.register({ Name = "ResourceService" })

function ResourceService:Start()
	-- TODO: wezly scinania/wydobycia -> surowce -> Inventory; respawn
end

return ResourceService
