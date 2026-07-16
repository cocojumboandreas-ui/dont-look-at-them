--!strict
-- Client entrypoint (StarterPlayerScripts.Client). Minimal for the first slice —
-- no controllers yet. Proves the Shared tree replicates and the client boots clean.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- Touch the shared Framework to confirm replication reached the client.
local _ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

print("[Client] booted")
