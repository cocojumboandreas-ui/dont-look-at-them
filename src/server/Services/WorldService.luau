--!strict
-- WorldService — swiat poza 4 obozami: mini-obozy, losowe domki/budowle i SKRZYNIE Z
-- RECEPTURAMI rozsiane po wyspie. STUB (noc 01.08). Docelowo: deterministyczne rozmieszczenie
-- z seeda / z markerow, stan splądrowania skrzyn w profilu-swiata. Zaleznosci: MarkerService,
-- CraftingService (receptury w skrzyniach), PersistenceService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local WorldService = ServiceRegistry.register({ Name = "WorldService" })

function WorldService:Start()
	-- TODO: rozmieszczenie mini-obozow/domkow/skrzyn + stan splądrowania
end

return WorldService
