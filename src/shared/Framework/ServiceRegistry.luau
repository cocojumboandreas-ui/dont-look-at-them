--!strict
-- Lightweight service registry providing a register/get/init/start lifecycle.
-- Services are plain tables with a unique `Name` and optional `Init`/`Start` methods.
--
-- DI model: service-locator, NOT constructor injection. A service resolves its
-- collaborators lazily inside `Start()` via `ServiceRegistry.get("Name")`. This is
-- safe because `init()` runs on EVERY service before `start()` runs on ANY service,
-- so by the time any `get()` fires in a Start, all services are already initialized.
-- (Ported verbatim from Brainrot_fighters — the minimal, dependency-free variant.)

export type Service = {
	Name: string,
	Init: ((self: Service) -> ())?,
	Start: ((self: Service) -> ())?,
	[any]: any,
}

local ServiceRegistry = {}
ServiceRegistry._services = {} :: { [string]: Service }
ServiceRegistry._started = false

-- Register a service. Returns the same table for convenient assignment.
function ServiceRegistry.register(service: Service): Service
	assert(service.Name, "Service must have a Name")
	assert(not ServiceRegistry._services[service.Name], `Service "{service.Name}" already registered`)
	ServiceRegistry._services[service.Name] = service
	return service
end

-- Retrieve a previously registered service by name.
function ServiceRegistry.get(name: string): Service
	local service = ServiceRegistry._services[name]
	assert(service, `Service "{name}" not found`)
	return service
end

-- Call Init on every registered service. Each call is isolated: one failing
-- service must not take the rest of the boot down with it (the init-cascade bug).
function ServiceRegistry.init()
	for _, service in ServiceRegistry._services do
		if service.Init then
			local ok, err = pcall(service.Init, service)
			if not ok then
				warn(`[ServiceRegistry] Init "{service.Name}" failed: {err}`)
			end
		end
	end
end

-- Call Start on every registered service. Safe to call once. Isolated like Init.
function ServiceRegistry.start()
	assert(not ServiceRegistry._started, "ServiceRegistry already started")
	ServiceRegistry._started = true
	for _, service in ServiceRegistry._services do
		if service.Start then
			local ok, err = pcall(service.Start, service)
			if not ok then
				warn(`[ServiceRegistry] Start "{service.Name}" failed: {err}`)
			end
		end
	end
end

return ServiceRegistry
