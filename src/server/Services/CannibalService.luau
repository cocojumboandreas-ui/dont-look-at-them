--!strict
-- CannibalService — katalog 12 typow (4 rodziny × 3 kategorie) + spawn/AI wysokiego
-- poziomu; zrodlo rigow dla obozow, watcherow, obrzedow, akcji. STUB (noc 01.08).
-- Dzis zalazek = DummyService (jeden nieruchomy kanibal). Docelowo: CannibalCatalog
-- (config-dane: typ -> wyglad/rig/zachowanie), SpawnCannibal(family, category, cf).
-- Kanibale i maski NIGDY ze sklepu (ARCHITEKT §7). Zaleznosci: GazeService, FootstepService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local CannibalService = ServiceRegistry.register({ Name = "CannibalService" })

function CannibalService:Start()
	-- TODO: katalog 12 typow + SpawnCannibal(family, category, cf); wchlonac DummyService
end

return CannibalService
