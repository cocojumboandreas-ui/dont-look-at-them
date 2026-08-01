--!strict
-- RitualService — skryptowane sceny kanibali, ktore trzeba UDOKUMENTOWAC (filar 3): obrzedy,
-- szamani, czczenie bozkow, straz przy 4 bramach, walki miedzy rodzinami. STUB (noc 01.08).
-- Docelowo: reżyseruje sceny w obozach, wystawia kontekst akcji dla ActionCatalogService w
-- chwili migawki. Moderacja: sugeruj nie pokazuj (ARCHITEKT §7). Zaleznosci: CannibalService,
-- ActionCatalogService, camp services.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local RitualService = ServiceRegistry.register({ Name = "RitualService" })

function RitualService:Start()
	-- TODO: sceny (obrzedy/straz/walki/czczenie) + kontekst akcji dla ActionCatalog
end

return RitualService
