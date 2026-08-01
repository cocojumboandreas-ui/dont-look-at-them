--!strict
-- PatrolService — patrole kanibali miedzy obozami. *** WSTRZYMANY ***. STUB (noc 01.08),
-- CELOWO NIE spawnuje niczego. Zablokowane do POMIARU przejezdnosci lasu: kanibal utyka w
-- gestych swierkach (ARCHITEKT §4; pomiar zamowiony 16.07, niedostarczony). Odblokowac dopiero
-- po pomiarze. Docelowo: sciezki patrolu z uwzglednieniem gestosci ForestData. Zaleznosci:
-- CannibalService, ForestService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local PatrolService = ServiceRegistry.register({ Name = "PatrolService" })

function PatrolService:Start()
	-- WSTRZYMANY: brak patroli do pomiaru przejezdnosci lasu. NIE odblokowywac bez pomiaru.
	warn("[PatrolService] WSTRZYMANY — patrole zablokowane do pomiaru przejezdnosci lasu")
end

return PatrolService
