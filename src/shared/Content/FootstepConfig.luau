--!strict
-- FootstepConfig — footstep sound ids per material. FILL THESE (Andreas): the
-- Creator Store is auth-locked here, so I won't guess ids. Put a VERIFIED
-- rbxassetid:// in each slot; leave "" to fall back to the engine's built-in
-- footstep (audible, just not differentiated yet).
--
-- Read by BOTH: server FootstepService (cannibal) + client (repoints the player's
-- built-in Running sound). One place to edit.

return {
	byMaterial = {
		Grass = "rbxassetid://135037154891351", -- szelest trawy (footstep grass 4, 0.38s)
		Sand = "rbxassetid://84209465430801", -- chrzest piachu (HL2 Sand footstep 1, 0.34s)
		Rock = "", -- kamien = default (brzmi jak beton, wg decyzji Andreasa)
	},
	default = "rbxasset://sounds/action_footsteps_plastic.mp3", -- engine built-in (concrete-like)
	swim = "rbxassetid://134896833025703", -- audible swim loop (CharacterAudio-Swim-loop, 4.7s)
}
