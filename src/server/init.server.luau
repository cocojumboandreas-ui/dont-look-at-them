--!strict
-- Server entrypoint (ServerScriptService.Server). Boots the service lifecycle.
-- Folder-scans Services/, requiring each so it self-registers, then runs Init -> Start.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

-- Require every service module so each registers itself. `.spec` modules are skipped.
local servicesFolder = script:FindFirstChild("Services")
if servicesFolder then
	for _, module in servicesFolder:GetChildren() do
		if module:IsA("ModuleScript") and not module.Name:match("%.spec$") then
			require(module)
		end
	end
end

print("[Server] Init phase ->")
ServiceRegistry.init()
print("[Server] Start phase ->")
ServiceRegistry.start()

print("[Server] booted")
