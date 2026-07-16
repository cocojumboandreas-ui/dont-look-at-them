--!strict
-- PLACEHOLDER — skeleton smoke-test only. Delete when the first real service
-- (Manekin) lands. Exists so (a) the Services/ folder syncs, and (b) the
-- Init -> Start lifecycle is visibly proven in the console.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local ExampleService = ServiceRegistry.register({ Name = "ExampleService" })

function ExampleService:Init()
	print("[ExampleService] Init")
end

function ExampleService:Start()
	print("[ExampleService] Start")
end

return ExampleService
