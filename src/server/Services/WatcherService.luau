--!strict
-- WatcherService — kanibal wychylajacy sie zza drzew; docelowe zrodlo napiecia przy dole
-- z pigmentem (ARCHITEKT §4, niezbudowany). STUB (noc 01.08). Docelowo: przy PigmentPit /
-- na sciezkach spawn watchera, ktory PATRZY (bez ataku), znika przy podejsciu — uczy zasady
-- "nie patrz" bez kosztu (FABULA §4). Zaleznosci: CannibalService, GazeService, MarkerService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local WatcherService = ServiceRegistry.register({ Name = "WatcherService" })

function WatcherService:Start()
	-- TODO: watcher zza drzew przy PigmentPit/sciezkach; patrzy, znika przy podejsciu
end

return WatcherService
