class_name FloeMatch
extends FloeRound
## Short matches in the small arenas: two teams of four, or eight penguins on their own. Who is full of snow becomes a snowman and is back after three
## seconds, so nobody ever sits and waits. The first with enough snowmen wins, or whoever leads when the time is over.

const EACH := 4
const SOLO := 8
## So many snowmen to win.
const GOAL: Dictionary[String, int] = {"team": 20, "solo": 10}
const LONG := 180.0
const BACK := 3.0
const SAFE := 2.5
const REGROW := 11.0
## Everybody comes gliding down from so high: at the start and back again.
const HIGH_START := 11.0
const HIGH_BACK := 5.5

## Snowmen made by every team.
var points: Array[int] = []
var nav: FloeNav
## Where things grow back: {at: Vector3, id: number in loot, left: seconds, gold}.
var treats: Array[Dictionary] = []


func _set_up(species: Array[String]) -> void:
	whale = 300.0
	_crates_due = [40.0, 85.0, 130.0]
	nav = FloeNav.new(land.data)
	for i in SOLO:
		_add(species[i], _team(i), _brain())
	points.resize(SOLO if mode == "solo" else 2)
	points.fill(0)
	var used: Array[Vector2] = []
	for who in fighters:
		var spots := _spots(who)
		for spot in spots:
			if not spot in used and not (who.human and absf(spot.y) > 4.0):
				used.append(spot)
				_stand(who, spot, HIGH_START)
				break
		var gun := FloeGuns.roll(random)
		gun.rarity = 0
		take(who, gun)
	for at in FloeArena.treats(land.map):
		treats.append({"at": at, "id": 0, "left": 0.0, "gold": treats.size() < 1})
	_regrow(0.0)


func _team(i: int) -> int:
	return (0 if i < EACH else 1) if mode == "team" else i


func _brain() -> GDScript:
	return FloeMatchBot


## Where one comes down.
func _spots(who: FloeFighter) -> Array[Vector2]:
	return FloeArena.homes(who.team) if mode == "team" else FloeArena.ALONE


func _stand(who: FloeFighter, at: Vector2, high: float) -> void:
	who.at = Vector3(at.x, land.ground(at, land.snow(at) + 0.5), at.y)
	who.at.y += high
	who.move = Vector3(0, -4.2, 0)
	who.yaw = atan2(-at.x, 0.0) if absf(at.x) > 15.0 and mode != "boss" else atan2(-at.x, -at.y)
	who.state = "fall"
	who.glides = true
	who.floor = false
	who.safe = SAFE + high / 4.2
	who.swims = false
	who.leap = false
	who.belly = false
	who.slide = 0.0
	who.rest = 0.0
	who.landed = 0.0


## Nobody has a friend to thaw here.
func friend(who: FloeFighter) -> FloeFighter:
	return who


func mates(_who: FloeFighter) -> Array[FloeFighter]:
	return []


func grace() -> float:
	return lerpf(5.0, 1.0, level)


func goal() -> int:
	return GOAL[mode]


func left() -> float:
	return maxf(0.0, LONG - time)


func walkable(at: Vector2) -> bool:
	return nav.walkable(at)


func path(from: Vector2, to: Vector2) -> PackedVector2Array:
	return nav.path(Vector3(from.x, land.snow(from), from.y), Vector3(to.x, land.snow(to), to.y))


func _break_ice(delta: float) -> void:
	_regrow(delta)


func _feel(who: FloeFighter, delta: float) -> void:
	who.safe = 0.0 if who.fire and who.safe < SAFE - 0.7 else maxf(0.0, who.safe - delta)
	super(who, delta)


# --- things ---

func _regrow(delta: float) -> void:
	for i in treats.size():
		var treat := treats[i]
		if loot.has(treat.id):
			continue
		treat.left -= delta
		if treat.left > 0.0:
			continue
		treat.left = REGROW * (2.0 if treat.gold else 1.0)
		var what := FloeGuns.roll(random, 1) if treat.gold or i % 3 != 2 else _treat()
		if treat.gold:
			what.rarity = maxi(2, int(what.rarity))
		var at: Vector3 = treat.at
		drop_loot(what, Vector2(at.x, at.z), at.y + 0.3)
		treat.id = _loot_id


func _bring_crates(delta: float) -> void:
	if not _crates_due.is_empty() and time > _crates_due[0]:
		_crates_due.remove_at(0)
		for i in 40:
			var at := Vector2(random.randf_range(-13, 13), random.randf_range(-13, 13))
			if walkable(at) and land.snow(at) > 0.8 and FloeLayout._free(land, at, 1.2) and _crate_fits(at):
				crates.append({"at": at, "high": 24.0, "open": false, "ground": land.snow(at)})
				crate_coming.emit(at)
				break
	for crate in crates:
		crate.high = maxf(0.0, float(crate.high) - 3.2 * delta)


func _crate_fits(_at: Vector2) -> bool:
	return true


# --- snowmen ---

func _full(who: FloeFighter, by: FloeFighter) -> void:
	who.state = "down"
	who.melt = 0.0
	who.helped = 0.0
	who.turbo = 0.0
	if by:
		points[by.team] += 1
	downed.emit(who, by)


func _frozen(who: FloeFighter, delta: float) -> void:
	who.melt += delta
	if who.melt < BACK:
		return
	# the place of the team (or anywhere) farthest from the others
	var spots := _spots(who)
	var best := spots[0]
	var far := -1.0
	for spot in spots:
		var near := 99.0
		for other in fighters:
			if other != who and other.state == "play":
				near = minf(near, other.ground_at().distance_to(spot) * (1.0 if enemies(who, other) else 3.0))
		near += random.randf() * 3.0
		if near > far:
			far = near
			best = spot
	_stand(who, best, HIGH_BACK)
	who.life = FloeFighter.LIFE
	who.shield = 0.0
	who.since_hit = 99.0
	who.melt = 0.0
	returned.emit(who)


# --- who wins ---

## The numbers of the teams, the best first.
func ranks() -> Array:
	var order := range(points.size())
	order.sort_custom(func(a: int, b: int) -> bool: return points[a] > points[b] if points[a] != points[b] else a < b)
	return order


func _count() -> void:
	var order := ranks()
	var best := points[order[0]]
	# as long as two are equal, the next snowman decides
	if best < goal() and (time < LONG or best == points[order[1]]):
		return
	for who in fighters:
		who.place = 1 + order.find(who.team)
		who.fire = false
	over = true
	finished.emit()
