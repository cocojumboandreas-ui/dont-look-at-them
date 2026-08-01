--!strict
-- TaskService — zadania KIERUNKOWE (FABULA §6: "idz za dzwiekiem" pojawia sie i znika
-- po wykonaniu; wskaznik kierunku). To STEROWANIE, nie napiecie — MOZE byc widoczne
-- (ARCHITEKT §6: "Zero UI dotyczy NAPIECIA, nie STEROWANIA").
--
-- Serwer przydziela/zamyka zadanie; klient rysuje tekst zadania + beacon-waypoint na
-- pozycji celu. Zadanie z targetPos+radius AUTO-domyka sie, gdy gracz dojdzie (+ opcjonalny
-- onComplete po stronie serwera, ktory pozwala orkiestratorowi ruszyc dalej).
--
-- Protokol remote `TaskUpdate` -> klient:
--   {action="assign", id, text, targetPos?}   {action="complete", id}

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ServiceRegistry = require(ReplicatedStorage.Shared.Framework.ServiceRegistry)

local TaskService = ServiceRegistry.register({ Name = "TaskService" })

-- [player] = { [id] = { onComplete: (() -> ())? } }
TaskService._active = {} :: { [Player]: { [string]: { onComplete: (() -> ())? } } }

export type TaskOpts = {
	id: string,
	text: string,
	targetPos: Vector3?,
	radius: number?,
	onComplete: (() -> ())?,
}

function TaskService:AssignTask(player: Player, opts: TaskOpts)
	local bag = self._active[player]
	if not bag then
		bag = {}
		self._active[player] = bag
	end
	bag[opts.id] = { onComplete = opts.onComplete }
	self._remote:FireClient(player, {
		action = "assign",
		id = opts.id,
		text = opts.text,
		targetPos = opts.targetPos,
	})

	if opts.targetPos then
		local radius = opts.radius or 18
		local target = opts.targetPos
		task.spawn(function()
			while self._active[player] and self._active[player][opts.id] do
				local c = player.Character
				local h = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
				if h and (h.Position - target).Magnitude < radius then
					self:CompleteTask(player, opts.id)
					break
				end
				task.wait(0.25)
			end
		end)
	end
end

function TaskService:CompleteTask(player: Player, id: string)
	local bag = self._active[player]
	local entry = bag and bag[id]
	if not entry then
		return
	end
	bag[id] = nil
	self._remote:FireClient(player, { action = "complete", id = id })
	if entry.onComplete then
		task.spawn(entry.onComplete)
	end
end

function TaskService:HasTask(player: Player, id: string): boolean
	local bag = self._active[player]
	return bag ~= nil and bag[id] ~= nil
end

function TaskService:Init()
	local r = ReplicatedStorage:FindFirstChild("TaskUpdate")
	if not r then
		r = Instance.new("RemoteEvent")
		r.Name = "TaskUpdate"
		r.Parent = ReplicatedStorage
	end
	self._remote = r
end

function TaskService:Start()
	Players.PlayerRemoving:Connect(function(player)
		self._active[player] = nil
	end)
	print("[TaskService] gotowy (zadania kierunkowe + waypoint)")
end

return TaskService
