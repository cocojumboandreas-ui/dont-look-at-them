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
		Grass = "", -- szelest trawy
		Sand = "", -- chrzest piachu
		Rock = "", -- kamien (teren skalny / Slate rdzen Mchu)
	},
	default = "rbxasset://sounds/action_footsteps_plastic.mp3", -- engine built-in fallback
}
