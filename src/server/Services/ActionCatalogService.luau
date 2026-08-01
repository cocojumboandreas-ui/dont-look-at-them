--!strict
-- ActionCatalogService — dokumentowanie 6 akcji kanibali (filar 3 zwyciestwa): koczowanie,
-- obchody, walki rodzin, straz przy bramach, obrzedy, czczenie bozkow. STUB (noc 01.08).
-- Docelowo: rozpoznaje, ze zdjecie uchwycilo dana akcje (kontekst od CannibalService/
-- RitualService w chwili migawki) -> ProgressionService:RecordAction(player, actionKey).
-- Zaleznosci: CannibalService, RitualService, CameraService/SessionService, ProgressionService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local ActionCatalogService = ServiceRegistry.register({ Name = "ActionCatalogService" })

function ActionCatalogService:Start()
	-- TODO: przy migawce sprawdz, jaka akcja trwa w kadrze -> RecordAction
end

return ActionCatalogService
