--!strict
-- PerfConfig — the performance contract of the "light world" architecture. The world
-- is DATA (ForestData); each client renders only its surroundings, sized to its
-- device tier. All perf budgets live here — services stay generic.
--
-- Tier selection: mobile starts LOW, desktop starts HIGH, then ADAPTS by measured
-- FPS (see ADAPT below) — a strong tablet climbs, a weak PC drops. No user setting.

export type Tier = {
	name: string,
	forestRadius: number, -- studs; chunks beyond get destroyed on this client
	fogEnd: number, -- hides the chunk edge; slightly under forestRadius
	fogStart: number,
	terrainDecoration: boolean, -- animated grass is a big mobile cost
	maxLocalLights: number, -- nearest-N PointLights stay enabled locally, rest off
	shadows: boolean, -- GlobalShadows locally
}

local PerfConfig = {}

PerfConfig.tiers = {
	LOW = {
		name = "LOW",
		forestRadius = 160,
		fogEnd = 150,
		fogStart = 60,
		terrainDecoration = false,
		maxLocalLights = 4,
		shadows = false,
	} :: Tier,
	MID = {
		name = "MID",
		forestRadius = 288,
		fogEnd = 270,
		fogStart = 120,
		terrainDecoration = false,
		maxLocalLights = 8,
		shadows = false,
	} :: Tier,
	HIGH = {
		name = "HIGH",
		forestRadius = 448,
		fogEnd = 430,
		fogStart = 220,
		terrainDecoration = true,
		maxLocalLights = 16,
		shadows = true,
	} :: Tier,
}

PerfConfig.ORDER = { "LOW", "MID", "HIGH" } -- adaptation ladder

-- Forest data + rendering
PerfConfig.CHUNK = 96 -- studs; grid cell of ForestData
PerfConfig.COLLIDE_RADIUS = 48 -- local collision only this close (player physics is client-owned)
PerfConfig.CHUNK_BUDGET_PER_STEP = 2 -- chunks built per 0.1s step (spread the work, no hitches)

-- Adaptive tier (client measures its own FPS)
PerfConfig.ADAPT = {
	WINDOW = 8, -- seconds of averaging per decision
	UP_FPS = 50, -- avg above -> promote one tier
	DOWN_FPS = 26, -- avg below -> demote one tier
	COOLDOWN = 20, -- seconds between switches (no oscillation)
}

-- Server-side forest proxy (invisible LOS/collision trunks around cannibals so the
-- gaze/photo raycasts still see a forest where it matters)
PerfConfig.PROXY_RADIUS = 96 -- studs around each cannibal home
PerfConfig.PROXY_REFRESH = 5 -- seconds between proxy sweeps

-- AI LOD: a cannibal with no player within this range skips its whole update
PerfConfig.AI_ACTIVE_RANGE = 160
PerfConfig.FOOTSTEP_RANGE = 80 -- beyond this no cannibal footstep sounds fire

return PerfConfig
