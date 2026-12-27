class_name FloeRound
extends RefCounted
## The rules of "the last one on the floe" without any pictures: six pairs of friends jump out of the whale, look for launchers and throw snow at each
## other while the ice breaks away from the edges. A penguin full of snow becomes an ice cube; the friend can thaw it. The last pair wins.

signal jumped_out(who: FloeFighter)
signal opened(who: FloeFighter)
signal landed(who: FloeFighter, hard: float)
signal bounced(who: FloeFighter)
signal splashed(who: FloeFighter)
signal shot(who: FloeFighter, kind: String)
signal burst(at: Vector3, blast: float, shot: Dictionary)
signal hurt(who: FloeFighter, by: FloeFighter, much: float)
signal downed(who: FloeFighter, by: FloeFighter)
signal helped(who: FloeFighter, by: FloeFighter)
signal gone(who: FloeFighter)
signal chest_opened(i: int)
signal got(who: FloeFighter, what: Dictionary)
signal cracking(cell: int)
signal warned(stage: int)
signal crate_coming(at: Vector2)
signal hooked(who: FloeFighter, victim: FloeFighter)
## The small arenas (FloeMatch): somebody is back.
signal returned(who: FloeFighter)
signal finished

const TEAMS := 6
const SKY := 46.0
const WHALE_SPEED := 11.0
const GLIDE_FROM := 19.0
const RUN := 5.6
const RUN_OTHERS := 4.7
const SWIM := 3.6
const PULL := 17.0
const JUMP := 7.4
const BOUNCE := 14.0
const STEEP := 1.5
const MELT := 15.0
const HELP := 2.2
## From how far a launcher on the snow can be changed for the one in hand.
const REACH := 2.1
## The whole ice: [second at which it starts to break, radius that stays].
const STAGES: Array[Vector2] = [Vector2(0, 110), Vector2(45, 66), Vector2(80, 45), Vector2(115, 29), Vector2(145, 17), Vector2(170, 9), Vector2(195, 0)]
const TREMBLE := 4.0
const SINKING := 2.2

## last: the big island; team, solo: FloeMatch; boss: FloeBoss.
var mode := "last"
var land: FloeLand
var things: Array[Dictionary] = []
var fighters: Array[FloeFighter] = []
var me: FloeFighter
var random := RandomNumberGenerator.new()
var time := 0.0
var over := false
## The way of the whale.
var whale_from := Vector2.ZERO
var whale_way := Vector2.RIGHT
var whale := 0.0
## Where the last firm ice will be.
var heart := Vector2.ZERO
var stage := 0
var ring := 110.0
## Cells: seconds until they tremble (or INF), sinking.
var _until: Dictionary[int, float] = {}
var sinking: Array[int] = []
var chests: Array[Dictionary] = []
## On the snow: {what: gun/cocoa/shield/basket, kind, rarity, at: Vector3, id, fresh: seconds}.
var loot: Dictionary[int, Dictionary] = {}
var _loot_id := 0
var shots: Array[Dictionary] = []
var _shot_id := 0
var crates: Array[Dictionary] = []
var _crates_due: Array[float] = [55.0, 100.0]
## 0 = easy .. 1 = hard.
var level := 0.1
## How wide the balls of the player hit (FloeAim.WIDE).
var wide := 0.80
var grid: AStarGrid2D


func _init(species: Array[String], how_hard: float, seed_ := randi(), mode_ := "last", map := "") -> void:
	random.seed = seed_
	level = how_hard
	mode = mode_
	land = FloeLand.new(map)
	things = FloeLayout.build(land)
	_set_up(species)


func _set_up(species: Array[String]) -> void:
	heart = [Vector2(-19, -33), Vector2(-5, 18), Vector2(20, 14), Vector2(28, -17), Vector2(18, 24), Vector2(-12, 5), Vector2(-20, 26)][random.randi() % 7]
	var a := random.randf() * TAU
	whale_way = Vector2.from_angle(a)
	whale_from = Vector2(0, -2) - whale_way * 82.0 + whale_way.orthogonal() * random.randf_range(-14, 14)
	for i in TEAMS * 2:
		_add(species[i], i / 2, FloeBot)
	_make_grid()
	var places: Array[Vector2] = FloeLayout.CHESTS.duplicate()
	for i in places.size():
		chests.append({"at": Vector3(places[i].x, land.ground(places[i], land.snow(places[i]) + 3.0), places[i].y), "open": false,
			"easy": not grid.is_point_solid(grid_cell(places[i])) or _walk_near(places[i])})
	for i in 34:  # things lying about
		var at := Vector2.ZERO
		for k in 60:
			at = Vector2(random.randf_range(-70, 70), random.randf_range(-54, 48))
			if walkable(at) and land.snow(at) > 0.8 and FloeLayout._free(land, at, 0.7):
				break
		drop_loot(FloeGuns.roll(random) if i % 3 != 2 else _treat(), at)


func _add(species: String, team: int, brain: GDScript) -> void:
	var who := FloeFighter.new()
	who.index = fighters.size()
	who.team = team
	who.species = species
	who.human = who.index == 0
	who.brain = brain.new(self, who)
	fighters.append(who)
	me = fighters[0]


## Lets go of everything, so that nothing stays in memory.
func close() -> void:
	for who in fighters:
		who.brain = null
		who.target = null
	shots.clear()


## Can one simply walk up to a chest there? (Not on the deck of the ship.)
func _walk_near(at: Vector2) -> bool:
	if land.ground(at, land.snow(at) + 3.0) > maxf(land.snow(at), 0.0) + 0.8:
		return false
	return [Vector2(1.3, 0), Vector2(-1.3, 0), Vector2(0, 1.3), Vector2(0, -1.3)].any(func(step_: Vector2) -> bool: return walkable(at + step_))


func friend(who: FloeFighter) -> FloeFighter:
	return fighters[who.index ^ 1]


func teams_left() -> int:
	var left := {}
	for who in fighters:
		if who.state != "out" and who.state != "down":
			left[who.team] = true
	return left.size()


func people_left() -> int:
	return fighters.filter(func(who: FloeFighter) -> bool: return who.state != "out").size()


# --- ways for the computer ---

func _make_grid() -> void:
	grid = AStarGrid2D.new()
	grid.region = Rect2i(0, 0, FloeLand.WIDE / 2, FloeLand.LONG / 2)
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	for y in grid.region.size.y:
		for x in grid.region.size.x:
			var at := FloeLand.FROM + Vector2(x * 2 + 1, y * 2 + 1)
			var high := land.ground(at, land.snow(at) + 6.0) if land.snow(at) < 0.2 or land.slope(at).length() > 1.0 else land.snow(at)
			var shut := high < -0.3 or (land.slope(at).length() > 1.25 and high < land.snow(at) + 0.1)
			for i in land.near(at):
				var solid := land.solids[i]
				if float(solid.top) > high + 0.6 and float(solid.low) < high + 1.2 and FloeLand._within(solid, at, 0.55):
					shut = true
			grid.set_point_solid(Vector2i(x, y), shut)


static func grid_cell(at: Vector2) -> Vector2i:
	return Vector2i(((at - FloeLand.FROM) / 2.0).floor()).clamp(Vector2i.ZERO, Vector2i(FloeLand.WIDE / 2 - 1, FloeLand.LONG / 2 - 1))


func walkable(at: Vector2) -> bool:
	return not grid.is_point_solid(grid_cell(at))


## Points on the way, without the first one.
func path(from: Vector2, to: Vector2) -> PackedVector2Array:
	var a := _open_cell(grid_cell(from))
	var b := _open_cell(grid_cell(to))
	var out_ := PackedVector2Array()
	for cell in grid.get_id_path(a, b, true).slice(1):
		out_.append(FloeLand.FROM + Vector2(cell) * 2.0 + Vector2.ONE)
	return out_


func _open_cell(cell: Vector2i) -> Vector2i:
	if not grid.is_point_solid(cell):
		return cell
	for far in range(1, 5):
		for x in range(-far, far + 1):
			for y in range(-far, far + 1):
				var other := cell + Vector2i(x, y)
				if maxi(absi(x), absi(y)) == far and grid.region.has_point(other) and not grid.is_point_solid(other):
					return other
	return cell


# --- one moment ---

func step(delta: float) -> void:
	if over:
		return
	time += delta
	if whale < 200.0:
		whale += WHALE_SPEED * delta
	_break_ice(delta)
	_bring_crates(delta)
	for who in fighters:
		if who.state == "out":
			continue
		if not who.human:
			who.brain.think(delta)
		_move(who, delta)
		if who.state == "play":
			_feel(who, delta)
			_throwing(who, delta)
			_collect(who)
		elif who.state == "down":
			_frozen(who, delta)
	_fly_shots(delta)
	_count()


func whale_at() -> Vector3:
	var p := whale_from + whale_way * whale
	return Vector3(p.x, SKY, p.y)


# --- moving ---

func leave_whale(who: FloeFighter) -> void:
	if who.state != "fly":
		return
	who.state = "fall"
	who.at = whale_at() + Vector3(random.randf_range(-1, 1), -7.0, random.randf_range(-1, 1))
	who.move = Vector3(whale_way.x, -0.3, whale_way.y) * WHALE_SPEED * 0.7
	who.yaw = atan2(whale_way.x, whale_way.y)
	jumped_out.emit(who)


func _move(who: FloeFighter, delta: float) -> void:
	match who.state:
		"fly":
			who.at = whale_at()
			if who.jump and whale > 14.0 or whale > 158.0:
				leave_whale(who)
			who.jump = false
			return
		"fall":
			_fall(who, delta)
			return
	var here := who.ground_at()
	var firm := land.snow(here)
	var want := who.want.limit_length() if who.state == "play" else Vector2.ZERO
	var speed := RUN if who.human else lerpf(RUN_OTHERS, 5.4, level)
	if who.cold > 0.0:
		speed *= 0.6
	var flat := Vector2(who.move.x, who.move.z)
	var carried := Vector2.ZERO
	if who.swims:
		flat = flat.lerp(want * SWIM, 1.0 - exp(-5.0 * delta))
		who.belly = false
		if want.length() > 0.3 or who.jump:  # penguins shoot out of the water
			var way := want.normalized() if want.length() > 0.3 else Vector2(sin(who.yaw), cos(who.yaw))
			for far: float in [1.0, 1.8, 2.6]:
				var shore := land.ground(here + way * far, 6.0)
				if shore > 0.1:
					who.move.y = sqrt(2.0 * PULL * (shore - who.at.y + 0.9))
					flat = way * maxf(3.4, far * 2.2)
					who.swims = false
					who.leap = true
					who.floor = false
					who.jumps += 1
					splashed.emit(who)
					break
	elif who.floor:
		var slope := land.slope(here) if firm > who.at.y - 0.1 else Vector2.ZERO
		var downhill := -slope.dot(want.normalized()) if want.length() > 0.3 else 0.0
		who.belly = downhill > (0.22 if who.belly else 0.42) and want.length() > 0.5 and who.state == "play"
		var ice := land.made_of(here) == FloeLand.Ground.ICE and firm > who.at.y - 0.1
		if who.belly:
			flat = flat.lerp(want * clampf(speed + downhill * 9.0, 7.5, 13.5), 1.0 - exp(-1.8 * delta))
		else:
			flat = flat.lerp(want * speed * (1.15 if ice else 1.0), 1.0 - exp(-(2.2 if ice else 11.0) * delta))
		if slope.length() > STEEP:
			flat -= slope.normalized() * 14.0 * delta
	else:
		flat = flat.lerp(want * maxf(speed, flat.length()), 1.0 - exp(-(0.6 if who.leap else 2.6) * delta))
	if who.floor and land.map:  # belts carry along, slides make one slide
		var under := land.under(here, who.at.y)
		if under.has("push"):
			carried = under.push
			if under.kind == "slide":
				who.belly = true
				who.yaw = lerp_angle(who.yaw, atan2(carried.x, carried.y), 1.0 - exp(-9.0 * delta))
	if who.jump and who.floor and who.state == "play":
		who.move.y = JUMP
		who.floor = false
		who.belly = false
		who.jumps += 1
	who.jump = false
	# across
	var to := here + (flat + carried) * delta
	if not who.human:  # the others make room; the player is never pushed
		for other in fighters:
			if other != who and other.state in ["play", "down"]:
				var away := to - other.ground_at()
				if away.length() < 1.05 and absf(other.at.y - who.at.y) < 1.4:
					to += (away.normalized() if away.length() > 0.02 else Vector2.RIGHT) * minf(1.05 - away.length(), 3.0 * delta)
	to = land.keep_out(to, who.at.y, FloeFighter.RADIUS)
	to = to.clamp(FloeLand.FROM + Vector2.ONE * 2.0, -FloeLand.FROM - Vector2.ONE * 2.0)
	var high := land.ground(to, who.at.y)
	if not who.swims and not who.leap and high > who.at.y + 0.02:
		var went := to.distance_to(here)
		if went > 0.0001 and (high - who.at.y) / went > STEEP + 0.4 and high - who.at.y > 0.03:  # too steep: along the wall
			var away := -land.slope(to)
			away = away.normalized() if away.length() > 0.01 else Vector2.ZERO
			to = here + (flat - away * minf(0.0, flat.dot(away))) * delta * 0.9 + away * delta
			to = land.keep_out(to, who.at.y, FloeFighter.RADIUS)
			high = land.ground(to, who.at.y)
			flat *= 0.9
	elif who.leap and high > who.at.y + 0.3:
		to = here
		high = land.ground(to, who.at.y)
	who.walked += to.distance_to(here) if who.floor else 0.0
	who.at.x = to.x
	who.at.z = to.y
	who.move.x = flat.x
	who.move.z = flat.y
	if want.length() > 0.1 and not (who.fire or who.target != null and who.human and who.fire):
		who.yaw = lerp_angle(who.yaw, atan2(want.x, want.y), 1.0 - exp(-12.0 * delta))
	elif who.fire:
		who.yaw = lerp_angle(who.yaw, atan2(who.aim.x, who.aim.z), 1.0 - exp(-16.0 * delta))
	# up and down
	if high < FloeLand.SEA - 0.45 and who.at.y <= -0.33 and who.move.y <= 0.0:
		if not who.swims:
			who.swims = true
			who.floor = false
			who.leap = false
			splashed.emit(who)
		who.at.y = lerpf(who.at.y, -0.40, 1.0 - exp(-6.0 * delta))
		who.move.y = 0.0
		return
	who.swims = false
	if who.floor and high > who.at.y - 0.55:
		who.at.y = high
		who.move.y = 0.0
	else:
		who.floor = false
		who.move.y -= PULL * delta
		who.at.y += who.move.y * delta
		if who.at.y <= high:
			_touch(who, high)


func _touch(who: FloeFighter, high: float) -> void:
	var hard := -who.move.y
	who.at.y = high
	for i in land.near(who.ground_at()):
		if (land.solids[i].kind as String).begins_with("jelly") and FloeLand._within(land.solids[i], who.ground_at(), 0.2) and absf(float(land.solids[i].top) - high) < 0.2 and who.state != "down":
			who.move.y = BOUNCE
			who.leap = false
			who.jumps += 1
			who.bounced += 1
			if who.state == "fall":
				_arrive(who)
			bounced.emit(who)
			return
	who.floor = true
	who.leap = false
	who.move.y = 0.0
	if hard > 5.0:
		landed.emit(who, hard)


func _fall(who: FloeFighter, delta: float) -> void:
	var here := who.ground_at()
	var high := maxf(land.ground(here, who.at.y), 0.0)
	var over_ := who.at.y - high
	if not who.glides and over_ < GLIDE_FROM:
		who.glides = true
		opened.emit(who)
	var want := who.want.limit_length()
	var flat := Vector2(who.move.x, who.move.z).lerp(want * (9.0 if who.glides else 12.0), 1.0 - exp(-2.2 * delta))
	who.move = Vector3(flat.x, lerpf(who.move.y, -4.2 if who.glides else -11.0, 1.0 - exp(-3.0 * delta)), flat.y)
	who.at += who.move * delta
	var kept := land.keep_out(who.ground_at(), who.at.y, FloeFighter.RADIUS).clamp(FloeLand.FROM + Vector2.ONE * 2.0, -FloeLand.FROM - Vector2.ONE * 2.0)
	who.at.x = kept.x
	who.at.z = kept.y
	if flat.length() > 0.6:
		who.yaw = lerp_angle(who.yaw, atan2(flat.x, flat.y), 1.0 - exp(-5.0 * delta))
	high = land.ground(kept, who.at.y)
	if who.at.y <= maxf(high, -0.35):
		if high < -0.4:
			who.at.y = -0.35
			_arrive(who)
			who.swims = true
			splashed.emit(who)
		else:
			_arrive(who)
			_touch(who, high)


func _arrive(who: FloeFighter) -> void:
	who.state = "play"
	who.glides = false
	who.landed = 0.0
	who.move.y = 0.0


# --- feeling ---

func _feel(who: FloeFighter, delta: float) -> void:
	who.landed += delta
	who.since_hit += delta
	who.turbo = maxf(0.0, who.turbo - delta)
	who.cold = maxf(0.0, who.cold - delta)
	if who.since_hit > 6.0 and who.life < FloeFighter.LIFE and not who.swims:
		who.life = minf(FloeFighter.LIFE, who.life + 5.0 * delta)
	var here := who.ground_at()
	if who.swims and (land.sunk[FloeLand.cell_index(here)] > 0.5 or here.distance_to(heart) > ring + 14.0) and time > STAGES[1].x:
		_lose(who, null, (5.0 if who.human else 9.0) * delta, false)
	var other := friend(who)
	if other != who and other.state == "down" and other.at.distance_to(who.at) < 2.3 and who.state == "play":
		other.helped += delta * (1.5 if who.human else 1.0)
		if other.helped >= HELP:
			other.state = "play"
			other.life = 60.0
			other.melt = 0.0
			other.helped = 0.0
			other.since_hit = 0.0
			helped.emit(other, who)


func _frozen(who: FloeFighter, delta: float) -> void:
	who.melt += delta
	var other := friend(who)
	if not (other.state == "play" and other.at.distance_to(who.at) < 2.3):
		who.helped = maxf(0.0, who.helped - delta)
	if who.melt > MELT and who.helped <= 0.0 or not other.active() and other.state != "fly":
		_leave(who)


func _leave(who: FloeFighter) -> void:
	if who.state == "out":
		return
	who.state = "out"
	for gun in who.bag:
		drop_loot({"what": "gun", "kind": gun.kind, "rarity": gun.rarity}, who.ground_at() + Vector2.from_angle(random.randf() * TAU) * 0.9)
	who.bag.clear()
	who.hand = -1
	gone.emit(who)


## Snow on a penguin. by = null: cold water.
func _lose(who: FloeFighter, by: FloeFighter, much: float, shown := true) -> void:
	if who.state != "play" or over or who.safe > 0.0:
		return
	who.since_hit = 0.0
	if by:
		if not by.human:
			much *= lerpf(0.42, 1.1, level) if who.human else (0.75 if who == friend(me) else 1.0)
		by.hits += 1
		var soaked := minf(who.shield, much)
		who.shield -= soaked
		who.life -= much - soaked
		who.brain.notice(by)
	else:
		who.life -= much
	if shown:
		hurt.emit(who, by, much)
	if who.life > 0.0:
		return
	who.life = 0.0
	who.shield = 0.0
	who.fire = false
	who.belly = false
	if by:
		by.knocked += 1
	_full(who, by)


## Full of snow: an ice cube.
func _full(who: FloeFighter, by: FloeFighter) -> void:
	var other := friend(who)
	if other.active() or other.state == "fly":
		who.state = "down"
		who.melt = 0.0
		who.helped = 0.0
		downed.emit(who, by)
	else:
		downed.emit(who, by)
		_leave(who)
		if other.state == "down":
			_leave(other)


func _count() -> void:
	var alive := {}
	for who in fighters:
		if who.state != "out" and who.state != "down":
			alive[who.team] = true
	for who in fighters:
		if who.place == 0 and not alive.has(who.team) and friend(who).state != "play":
			who.place = alive.size() + 1
	if alive.size() <= 1:
		for who in fighters:
			if alive.has(who.team):
				who.place = 1
		over = true
		finished.emit()


# --- throwing ---

## How long the others leave the player alone after the landing.
func grace() -> float:
	return lerpf(22.0, 3.0, level)


## Everybody a snowball can hit.
func targets() -> Array[FloeFighter]:
	return fighters


func enemies(a: FloeFighter, b: FloeFighter) -> bool:
	return a.team != b.team


## The best one to throw at: near the direction one looks to, in reach, not behind a wall.
func find_target(who: FloeFighter, way: Vector3, wide: float) -> FloeFighter:
	var gun: Dictionary = FloeGuns.KINDS[who.launcher()]
	var best: FloeFighter = null
	var score := INF
	var flat := Vector2(way.x, way.z).normalized()
	for other in targets():
		if other.state != "play" or not enemies(who, other):
			continue
		var to := other.ground_at() - who.ground_at()
		var far := to.length()
		if far - other.broad > float(gun.range) * 1.1:
			continue
		var off := absf(flat.angle_to(to)) if far > 0.8 else 0.0
		if off > wide + (0.6 + other.broad) / maxf(1.0, far):
			continue
		var value := off * 14.0 + far * 0.5 + other.broad - (3.0 if other == who.target else 0.0)
		if value < score and land.sees(who.middle() + Vector3(0, 0.3, 0), other.seen_from(who.at) + Vector3(0, 0.2, 0)):
			score = value
			best = other
	return best


## Direction for hitting someone who walks, with the drop of the ball.
func lead(who: FloeFighter, other: FloeFighter) -> Vector3:
	var gun: Dictionary = FloeGuns.KINDS[who.launcher()]
	var from := muzzle(who)
	var to := other.seen_from(who.at)
	var speed: float = gun.speed
	if speed <= 0.0:
		return (to - from).normalized()
	var t := from.distance_to(to) / speed
	to += Vector3(other.move.x, 0.0, other.move.z) * t * 0.85
	t = from.distance_to(to) / speed
	to.y += 0.5 * float(gun.drop) * t * t
	return (to - from).normalized()


func muzzle(who: FloeFighter) -> Vector3:
	return who.at + Vector3(0, 0.75, 0) + Vector3(sin(who.yaw), 0, cos(who.yaw)) * 0.55


func _throwing(who: FloeFighter, delta: float) -> void:
	who.wait = maxf(0.0, who.wait - delta)
	var gun: Dictionary = FloeGuns.KINDS[who.launcher()]
	var mine: Dictionary = who.bag[who.hand] if who.launcher() != "hand" else {}
	if who.reload > 0.0:
		who.reload -= delta
		if who.reload <= 0.0 and mine:
			mine.load = float(gun.load)
	elif mine and float(gun.load) > 0.0 and mine.load <= 0.0:
		who.reload = gun.fill
	elif mine and not who.fire and who.wait <= 0.0 and mine.load < gun.load:  # fills up quietly
		mine.load = minf(gun.load, mine.load + float(gun.load) * delta / 3.5)
	if not who.fire or who.wait > 0.0 or who.reload > 0.0 or who.swims:
		return
	var more: float = FloeGuns.MORE[who.rarity()]
	if gun.way == "wind":
		if who.turbo <= 0.0:
			mine.load -= delta
		_blow(who, gun, more, delta)
		return
	who.wait = float(gun.wait) * (0.6 if who.turbo > 0.0 else 1.0)
	if float(gun.load) > 0.0 and who.turbo <= 0.0:
		mine.load -= 1.0
	shot.emit(who, who.launcher())
	var from := muzzle(who)
	for i in int(gun.get("count", 1)):
		var way := who.aim
		var wild: float = gun.spread
		if wild > 0.0:
			way = (way + Vector3(random.randf_range(-1, 1), random.randf_range(-0.6, 0.6), random.randf_range(-1, 1)) * wild).normalized()
		_shot_id += 1
		shots.append({"id": _shot_id, "by": who, "kind": who.launcher(), "at": from, "from": from, "move": way * float(gun.speed), "drop": gun.drop, "hurt": float(gun.hurt) * more,
			"left": float(gun.range) * 1.25 / float(gun.speed), "blast": float(gun.get("blast", 0.0)), "bounce": int(gun.get("bounce", 0)), "rarity": who.rarity()})


## Does the wind of a hair dryer blow now?
func blows(who: FloeFighter) -> bool:
	return who.state == "play" and who.fire and who.wait <= 0.0 and who.reload <= 0.0 and not who.swims and who.launcher() == "dryer"


func _blow(who: FloeFighter, gun: Dictionary, more: float, delta: float) -> void:
	for other in targets():
		if other.state != "play" or not enemies(who, other):
			continue
		var to := other.seen_from(who.at) - who.middle()
		if to.length() - other.broad * 1.5 > float(gun.range) or who.aim.angle_to(to) > float(gun.spread) + 0.12 or not land.sees(who.middle(), other.seen_from(who.at)):
			continue
		other.cold = 0.5
		var push := Vector2(to.x, to.z).normalized() * 9.0 * delta
		if not other.human and other.broad <= 0.0:
			other.move.x += push.x
			other.move.z += push.y
		_lose(other, who, float(gun.hurt) * more * delta, fmod(time, 0.25) < delta)


func _fly_shots(delta: float) -> void:
	var left: Array[Dictionary] = []
	for one in shots:
		one.left -= delta
		var stays: bool = one.left > 0.0
		var speed: Vector3 = one.move
		speed.y -= float(one.drop) * delta
		one.move = speed
		var way := speed * delta
		var parts := maxi(1, ceili(way.length() / 0.7))
		for i in parts:
			if not stays:
				break
			var at: Vector3 = one.at + way / parts
			one.at = at
			var victim := _touched(one, at)
			if victim:
				stays = false
				if one.kind == "rod":
					_hook(one.by, victim)
				if one.blast > 0.0:
					_blast(one, at)
				else:
					_lose(victim, one.by, one.hurt)
					burst.emit(at, 0.0, one)
			elif at.y < FloeLand.SEA - 0.1 or land.blocked(at):
				if one.bounce > 0 and at.y > 0.0:
					one.bounce -= 1
					speed = Vector3(speed.x * 0.6, absf(speed.y) * 0.55 + 1.5, speed.z * 0.6)
					one.move = speed
					one.at = at - way / parts + Vector3(0, 0.1, 0)
					break
				stays = false
				if one.kind == "rod" and at.y > 0.3 and (one.by as FloeFighter).state == "play":  # pulls oneself to a wall
					var by: FloeFighter = one.by
					var to := at - by.at
					by.move = Vector3(to.x, 0, to.z).limit_length(11.0) + Vector3(0, clampf(to.y * 1.6 + 5.0, 5.0, 11.0), 0)
					by.floor = false
					by.leap = true
				if one.blast > 0.0:
					_blast(one, at)
				else:
					burst.emit(at, 0.0, one)
		if stays:
			left.append(one)
		elif one.left <= 0.0 and one.blast > 0.0:
			_blast(one, one.at)
	shots = left


func _touched(one: Dictionary, at: Vector3) -> FloeFighter:
	var by: FloeFighter = one.by
	var room := wide if by.human else 0.55
	for other in targets():
		if other.state != "play" or other.team == by.team:
			continue
		if other.broad > 0.0:
			if Vector2(at.x - other.at.x, at.z - other.at.z).length() < other.broad + 0.2 and at.y > other.at.y - 0.25 and at.y < other.at.y + other.tall:
				return other
			continue
		if absf(at.x - other.at.x) < room and absf(at.z - other.at.z) < room and at.y > other.at.y - 0.25 and at.y < other.at.y + (0.9 if other.belly else other.tall):
			return other
	return null


func _hook(by: FloeFighter, victim: FloeFighter) -> void:
	hooked.emit(by, victim)
	if victim.human or victim.broad > 0.0:
		return  # nobody drags the player about
	var to := by.at - victim.at
	victim.move = Vector3(to.x, 0, to.z) * 1.5 + Vector3(0, 5.0, 0)
	victim.floor = false
	victim.leap = true


func _blast(one: Dictionary, at: Vector3) -> void:
	burst.emit(at, one.blast, one)
	for other in targets():
		if other.state != "play" or other.team == (one.by as FloeFighter).team:
			continue
		var far := maxf(0.0, other.middle().distance_to(at) - other.broad)
		if far < float(one.blast):
			_lose(other, one.by, float(one.hurt) * lerpf(1.0, 0.45, far / float(one.blast)))


# --- things to find ---

func _treat() -> Dictionary:
	return {"what": ["cocoa", "cocoa", "shield", "shield", "basket"][random.randi() % 5]}


func drop_loot(what: Dictionary, at: Vector2, feet := NAN) -> void:
	_loot_id += 1
	what.id = _loot_id
	what.at = Vector3(at.x, land.ground(at, land.snow(at) + 3.0 if is_nan(feet) else feet), at.y)
	what.fresh = time
	loot[_loot_id] = what


func _collect(who: FloeFighter) -> void:
	for i in chests.size():
		var chest := chests[i]
		if not chest.open and (chest.at as Vector3).distance_to(who.at) < 1.5:
			chest.open = true
			var middle := Vector2(chest.at.x, chest.at.z)
			# towards the finder, so nothing lands behind a wall
			var way := (who.ground_at() - middle).normalized()
			drop_loot(FloeGuns.roll(random, 1 if random.randf() < 0.25 else 0), middle + way.rotated(0.7) * 1.3)
			drop_loot(_treat(), middle + way.rotated(-0.7) * 1.3)
			chest_opened.emit(i)
	for crate in crates:
		if crate.high <= 0.0 and not crate.open and Vector2(crate.at).distance_to(who.ground_at()) < 1.6:
			crate.open = true
			var way := (who.ground_at() - Vector2(crate.at)).normalized()
			var best := FloeGuns.roll(random)
			best.rarity = 3
			drop_loot(best, Vector2(crate.at) + way.rotated(0.8) * 1.3)
			drop_loot({"what": "shield"}, Vector2(crate.at) + way * 1.5)
			drop_loot({"what": "cocoa"}, Vector2(crate.at) + way.rotated(-0.8) * 1.3)
	for id: int in loot.keys():
		var one := loot[id]
		if time - float(one.fresh) < 0.45 or (one.at as Vector3).distance_to(who.at) > 1.15:
			continue
		if who.asks and one.what == "gun" and who.bag.size() > 1 and not _holds(who, one.kind):
			continue  # offer()
		if take(who, one):
			loot.erase(id)
			got.emit(who, one)


func _holds(who: FloeFighter, kind: String) -> bool:
	return who.bag.any(func(gun: Dictionary) -> bool: return gun.kind == kind)


## The nearest launcher that could be changed for the one in hand (its number in loot), 0 = none.
func offer(who: FloeFighter) -> int:
	if who.state != "play" or who.bag.size() < 2 or who.hand < 0:
		return 0
	var best := 0
	var near := REACH
	for id in loot:
		var one := loot[id]
		if one.what == "gun" and not _holds(who, one.kind):
			var far := (one.at as Vector3).distance_to(who.at)
			if far < near:
				near = far
				best = id
	return best


## The launcher from the snow into the hand, the one from the hand onto the snow, where the other one lay.
func swap(who: FloeFighter, id: int) -> bool:
	if not loot.has(id) or id != offer(who):
		return false
	var one := loot[id]
	var old := who.bag[who.hand]
	loot.erase(id)
	who.bag[who.hand] = {"kind": one.kind, "rarity": one.rarity, "load": float(FloeGuns.KINDS[one.kind].load)}
	who.reload = 0.0
	who.wait = maxf(who.wait, 0.25)
	drop_loot({"what": "gun", "kind": old.kind, "rarity": old.rarity}, Vector2(one.at.x, one.at.z), one.at.y)
	got.emit(who, one)
	return true


## Would it be of use?
func useful(who: FloeFighter, one: Dictionary) -> bool:
	match one.what:
		"cocoa":
			return who.life < FloeFighter.LIFE - 5.0
		"shield":
			return who.shield < 95.0
		"basket":
			return true
	if who.bag.size() < 2:
		return not who.bag.any(func(gun: Dictionary) -> bool: return gun.kind == one.kind and gun.rarity >= one.rarity)
	return int(one.rarity) > int(who.bag[_worst(who)].rarity) or who.bag.any(func(gun: Dictionary) -> bool: return gun.kind == one.kind and gun.rarity < one.rarity)


func _worst(who: FloeFighter) -> int:
	return 1 if who.bag.size() > 1 and int(who.bag[1].rarity) < int(who.bag[0].rarity) else 0


func take(who: FloeFighter, one: Dictionary) -> bool:
	if not useful(who, one):
		return false
	match one.what:
		"cocoa":
			who.life = minf(FloeFighter.LIFE, who.life + 50.0)
		"shield":
			who.shield = minf(100.0, who.shield + 50.0)
		"basket":
			who.turbo = 10.0
		"gun":
			var gun := {"kind": one.kind, "rarity": one.rarity, "load": float(FloeGuns.KINDS[one.kind].load)}
			var same := who.bag.find_custom(func(old: Dictionary) -> bool: return old.kind == one.kind)
			var was := who.rarity() if who.hand >= 0 else -1
			if same >= 0:
				who.bag[same] = gun
			elif who.bag.size() < 2:
				who.bag.append(gun)
				if int(gun.rarity) > was:
					change(who, who.bag.size() - 1)
			else:
				var worst := _worst(who)
				var old := who.bag[worst]
				who.bag[worst] = gun
				drop_loot({"what": "gun", "kind": old.kind, "rarity": old.rarity}, who.ground_at() - Vector2(sin(who.yaw), cos(who.yaw)) * 1.0)
				change(who, worst)
	return true


func change(who: FloeFighter, hand: int) -> void:
	if hand < who.bag.size() and hand != who.hand:
		who.hand = hand
		who.reload = 0.0
		who.wait = maxf(who.wait, 0.25)


func _bring_crates(delta: float) -> void:
	if not _crates_due.is_empty() and time > _crates_due[0]:
		_crates_due.remove_at(0)
		for i in 40:
			var at := heart + Vector2.from_angle(random.randf() * TAU) * random.randf() * STAGES[mini(stage + 1, STAGES.size() - 2)].y * 0.8
			if walkable(at) and land.snow(at) > 0.8 and FloeLayout._free(land, at, 1.0):
				crates.append({"at": at, "high": 30.0, "open": false, "ground": land.snow(at)})
				crate_coming.emit(at)
				break
	for crate in crates:
		crate.high = maxf(0.0, float(crate.high) - 3.2 * delta)


# --- the ice ---

func _break_ice(delta: float) -> void:
	if stage + 1 < STAGES.size() and time > STAGES[stage + 1].x - 8.0 and ring == STAGES[stage].y:
		ring = STAGES[stage + 1].y
		warned.emit(stage + 1)
	if stage + 1 < STAGES.size() and time > STAGES[stage + 1].x:
		stage += 1
		for i in land.sunk.size():
			var far := FloeLand.cell_middle(i).distance_to(heart)
			if not _until.has(i) and far > ring:
				_until[i] = lerpf(11.0, 0.0, clampf((far - ring) / 22.0, 0.0, 1.0)) + random.randf_range(0.0, 3.0)
	for i: int in _until.keys():
		var left := _until[i]
		if left == INF:
			continue
		_until[i] = left - delta
		if left > 0.0 and left <= delta:
			cracking.emit(i)
		if left < -TREMBLE:
			_until[i] = INF
			sinking.append(i)
	for i: int in sinking.duplicate():
		land.sunk[i] = minf(1.0, land.sunk[i] + delta / SINKING)
		if land.sunk[i] >= 1.0:
			sinking.erase(i)
			_close(i)


## 0..1: how much the cell shakes.
func trembles(i: int) -> float:
	var left: float = _until.get(i, INF)
	return clampf(-left / TREMBLE, 0.0, 1.0) if left <= 0.0 else 0.0


## Nobody walks over water, and what lay there is gone.
func _close(i: int) -> void:
	var middle := FloeLand.cell_middle(i)
	var from := grid_cell(middle - Vector2.ONE * 5.0)
	var to := grid_cell(middle + Vector2.ONE * 5.0)
	for x in range(from.x, to.x + 1):
		for y in range(from.y, to.y + 1):
			if FloeLand.cell_index(FloeLand.FROM + Vector2(x * 2 + 1, y * 2 + 1)) == i:
				grid.set_point_solid(Vector2i(x, y))
	for id: int in loot.keys():
		if FloeLand.cell_index(Vector2(loot[id].at.x, loot[id].at.z)) == i:
			loot.erase(id)
	for chest in chests:
		if FloeLand.cell_index(Vector2(chest.at.x, chest.at.z)) == i:
			chest.open = true


## Is it wise to stand here?
func safe(at: Vector2) -> bool:
	var i := FloeLand.cell_index(at)
	return land.sunk[i] <= 0.0 and trembles(i) <= 0.0 and at.distance_to(heart) < maxf(ring, 6.0)
