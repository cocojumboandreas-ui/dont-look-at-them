--!strict
-- GazeConfig — ALL gameplay numbers for the gaze/photo loop live here.
-- Framework stays generic; game-specific tuning belongs in Content.

return {
	-- Looking detection (server reads HumanoidRootPart.LookVector — authoritative)
	GAZE_RANGE = 80, -- studs; beyond this, looking does nothing
	GAZE_NEAR = 15, -- studs; at/under this, full weight. Between NEAR..RANGE it fades.

	-- Three cones, narrowest first. PHOTO must be TIGHTER than gaze so every photo
	-- is by definition inside the staring cone: to aim IS to stare, and staring costs.
	PHOTO_DOT = 0.96, -- ~16 deg. The shot — he must be dead centre.
	PLAYER_GAZE_DOT = 0.94, -- ~20 deg. Staring is an ACT, not an accident.
	NPC_SEE_DOT = 0.80, -- ~74 deg. His peripheral vision — being seen is passive.

	-- Suspicion accrual (per second) — tuned for the "dance":
	--   0 -> STAGE_1 in ~2.1s (time to frame); 0 -> 1.0 pure staring ~8.3s;
	--   0.50 -> 1.0 under mutual gaze ~1.7s (the reaction window: you see the
	--   head turn and have 1.7s to look away). DECAY at half RISE_BASE so
	--   repeated glances ACCUMULATE — you cannot spam looks.
	RISE_BASE = 0.12, -- you look at him
	RISE_MUTUAL = 0.30, -- you look at him AND he looks back
	DECAY = 0.06, -- you are not looking (falls SLOWLY, never snap to 0)

	-- Stage thresholds (suspicion 0..1) — the whole interface is his body
	STAGE_1 = 0.25, -- interrupts idle, freezes
	STAGE_2 = 0.50, -- slowly turns head toward you
	STAGE_3 = 0.75, -- turns torso, straightens
	STAGE_4 = 1.00, -- the scream, starts chasing
	CUE_HYSTERESIS = 0.05, -- cue disarms only below (threshold - this), so a suspicion
	-- jittering around a threshold can't replay the grunt every frame

	-- Photo
	PHOTO_RANGE = 25, -- must get CLOSE to shoot; the approach is free, the shot is not
	PHOTO_FACING_MAX = 0.30, -- dot(npcLook, dirToPlayer) above this = FRONT = does not count

	-- Chase (a STATE with its own exits, not a function of suspicion)
	CHASE_TIMEOUT = 12, -- s of chasing before he gives up
	CHASE_GIVEUP_DIST = 120, -- studs; beyond this he stops
	CHASE_LOS_GRACE = 3, -- s of no line of sight before he loses you
	CHASE_EXIT_SUSP = 0.3, -- suspicion after giving up: alert, but not chasing
}
