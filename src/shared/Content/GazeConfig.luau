--!strict
-- GazeConfig — ALL gameplay numbers for the gaze/photo loop live here.
-- Framework stays generic; game-specific tuning belongs in Content.

return {
	-- Looking detection (server reads HumanoidRootPart.LookVector — authoritative)
	GAZE_DOT = 0.85, -- cos of half-cone (~32 deg): dot above this = "looking at"
	GAZE_RANGE = 80, -- studs; beyond this, looking does nothing

	-- Suspicion accrual (per second)
	RISE_BASE = 0.35, -- you look at him
	RISE_MUTUAL = 0.90, -- you look at him AND he looks back
	DECAY = 0.12, -- you are not looking (falls SLOWLY, never snap to 0)

	-- Stage thresholds (suspicion 0..1) — the whole interface is his body
	STAGE_1 = 0.25, -- interrupts idle, freezes
	STAGE_2 = 0.50, -- slowly turns head toward you
	STAGE_3 = 0.75, -- turns torso, straightens
	STAGE_4 = 1.00, -- print("[Kanibal] wie") — walking not yet

	-- Photo
	PHOTO_RANGE = 60,
	PHOTO_FACING_MAX = 0.30, -- dot(npcLook, dirToPlayer) above this = FRONT = does not count
}
