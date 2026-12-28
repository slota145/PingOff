class_name FloeRound
extends RefCounted
## The rules of "the last one on the floe" without any pictures: ten pairs (or seven teams of three) of friends jump out of the whale, look for launchers and throw snow at each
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
## Up through the door of the slide tower, or thrown up by a geyser (hot = by the volcano).
signal lifted(who: FloeFighter)
signal spouted(who: FloeFighter, hot: bool)
signal rode(who: FloeFighter, on: bool)
signal rocket_started
## Throws itself on the belly.
signal slid(who: FloeFighter)
## Knocked over by somebody on the belly, or by a kicked ice cube (cube): the how manieth at once.
signal bowled(who: FloeFighter, by: FloeFighter, count: int, cube: bool)
signal cube_kicked(who: FloeFighter, by: FloeFighter)
signal cube_bumped(who: FloeFighter)
## A snowball of the player on the head.
signal dinged(who: FloeFighter, at: Vector3)
signal finished

## Penguins in a team: teams.
const TEAMS: Dictionary[int, int] = {2: 10, 3: 7}
const SKY := 46.0
const WHALE_SPEED := 14.0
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
## The slide on the belly: how fast it starts, how long it lasts, the rest after it; a run gets faster by this part.
const SLIDE := 12.5
const SLIDE_TIME := 0.95
const SLIDE_REST := 0.8
const PACE := 0.18
## Who is hit by a slide does a somersault and gets so much snow; a kicked ice cube: speed, seconds, snow. A snowball on the head does so much more.
const BOWL := 18.0
const TUMBLE := 1.15
const KICK := 15.0
const KICK_TIME := 1.7
const CUBE_HIT := 34.0
const DING := 1.5
## From how far a launcher on the snow can be changed for the one in hand.
const REACH := 2.1
## The sledge with a propeller: over snow and water.
const DRIVE := 12.5
const DRIVE_OTHERS := 9.5
const BOARD := 2.8
const SEATS: Array[Vector2] = [Vector2(0.25, 0.42), Vector2(-0.65, 0.42), Vector2(-1.45, 1.1)]
const SPOUT := 36.0
## The rocket flies away before its ice breaks.
const ROCKET := Vector2(90, -52)
## The whole ice: [second at which it starts to break, radius that stays].
const STAGES: Array[Vector2] = [Vector2(0, WHOLE), Vector2(50, 86), Vector2(85, 56), Vector2(118, 34), Vector2(146, 19), Vector2(170, 10), Vector2(195, 0)]
const WHOLE := 170.0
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
## How far it flies over the island.
var whale_long := 158.0
## Penguins in a team, and teams.
var pals := 2
var teams := 10
## {at: Vector3, yaw, riders: [numbers of penguins]}.
var sledges: Array[Dictionary] = []
## Seconds since the rocket has started, -1 = it stands there.
var rocket := -1.0
## Where the last firm ice will be.
var heart := Vector2.ZERO
var stage := 0
var ring := WHOLE
## Cells: seconds until they tremble (or INF), sinking.
var _until: Dictionary[int, float] = {}
var sinking: Array[int] = []
var chests: Array[Dictionary] = []
## A launcher the player looks for (a task): the next chest they open has it.
var wish := ""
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


func _init(species: Array[String], how_hard: float, seed_ := randi(), mode_ := "last", map := "", pals_ := 2) -> void:
	pals = pals_
	teams = TEAMS[pals]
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
	var half := 1.0 / sqrt(pow(whale_way.x / 112.0, 2.0) + pow(whale_way.y / 68.0, 2.0))
	whale_long = half * 2.0 - 4.0
	whale_from = Vector2(0, -2) - whale_way * half + whale_way.orthogonal() * random.randf_range(-14, 14)
	for i in teams * pals:
		_add(species[i], i / pals, FloeBot)
	_make_grid()
	var places: Array[Vector2] = FloeLayout.CHESTS.duplicate()
	for i in places.size():
		chests.append({"at": Vector3(places[i].x, land.ground(places[i], land.snow(places[i]) + 3.0), places[i].y), "open": false,
			"easy": not grid.is_point_solid(grid_cell(places[i])) or _walk_near(places[i])})
	for one in FloeLayout.SLEDGES:
		sledges.append({"at": Vector3(one.x, land.ground(Vector2(one.x, one.y), 99.0 if land.snow(Vector2(one.x, one.y)) < 0.0 else land.snow(Vector2(one.x, one.y)) + 0.3), one.y), "yaw": one.z, "riders": []})
	for i in 58:  # things lying about
		var at := Vector2.ZERO
		for k in 90:
			at = Vector2(random.randf_range(-117, 111), random.randf_range(-62, 60))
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
	who.head = maxf(1.05, _head(species)) - 0.18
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


## The one of the team that counts most: for the others the first of the team, for that one the nearest who is still there.
func friend(who: FloeFighter) -> FloeFighter:
	if pals == 2:
		return fighters[who.index ^ 1]
	var lead := fighters[who.team * pals]
	if who != lead and lead.state != "out":
		return lead
	var best: FloeFighter = null
	for one in mates(who):
		if best == null or _worth(one, who) < _worth(best, who):
			best = one
	return best


func _worth(one: FloeFighter, for_: FloeFighter) -> float:
	return one.at.distance_to(for_.at) + (1000.0 if one.state == "out" else 0.0)


## The others of the team.
func mates(who: FloeFighter) -> Array[FloeFighter]:
	var out_: Array[FloeFighter] = []
	for i in pals:
		var one := fighters[who.team * pals + i]
		if one != who:
			out_.append(one)
	return out_


## The nearest ice cube of the team (or null).
func fallen(who: FloeFighter) -> FloeFighter:
	var best: FloeFighter = null
	for one in mates(who):
		if one.state == "down" and (best == null or one.at.distance_squared_to(who.at) < best.at.distance_squared_to(who.at)):
			best = one
	return best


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
			var high := land.ground(at, maxf(land.snow(at), 0.0) + 6.0) if land.snow(at) < 0.2 or land.slope(at).length() > 1.0 else land.snow(at)
			for i in land.near(at):  # on the boards, also where they lie over the shore
				if land.solids[i].kind == "bridge" and FloeLand._within(land.solids[i], at, 0.0):
					high = maxf(high, land.solids[i].top)
			var shut := high < -0.3 or (land.slope(at).length() > 1.25 and high < land.snow(at) + 0.1)
			for i in land.near(at):
				var solid := land.solids[i]
				if float(solid.top) > high + 0.6 and float(solid.low) < high + 1.2 and FloeLand._within(solid, at, 0.2 if solid.kind == "bridge" else 0.55):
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
	if whale < whale_long + 42.0:
		whale += WHALE_SPEED * delta
	_break_ice(delta)
	_bring_crates(delta)
	if rocket >= 0.0:
		rocket += delta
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
	_wait_sledges()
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
			if who.jump and whale > 14.0 or whale > whale_long:
				leave_whale(who)
			who.jump = false
			return
		"fall":
			_fall(who, delta)
			return
	if who.sledge >= 0 and who.seat > 0:
		return  # the driver takes it along
	var drives := who.sledge >= 0
	var here := who.ground_at()
	var firm := land.snow(here)
	who.tumble = maxf(0.0, who.tumble - delta)
	who.glide = maxf(0.0, who.glide - delta) if who.state == "down" else 0.0
	var want := who.want.limit_length() if who.state == "play" and who.tumble <= 0.0 else Vector2.ZERO
	var speed := RUN if who.human else lerpf(RUN_OTHERS, 5.4, level)
	if drives:
		speed = DRIVE if who.human else DRIVE_OTHERS
	if who.cold > 0.0:
		speed *= 0.6
	who.rest = maxf(0.0, who.rest - delta)
	who.slip = maxf(0.0, who.slip - delta)
	who.pace = clampf(who.pace + (delta / 1.3 if want.length() > 0.85 and not who.fire and not drives and not who.swims else -delta * 2.5), 0.0, 1.0)
	if who.swims or drives or who.state != "play":
		who.slide = 0.0
	var flat := Vector2(who.move.x, who.move.z)
	var carried := Vector2.ZERO
	if who.swims:
		flat = flat.lerp(want * (speed * 0.8 if drives else SWIM), 1.0 - exp(-(2.0 if drives else 5.0) * delta))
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
		if who.slip > 0.0 and who.slide <= 0.0 and who.rest <= 0.0 and not drives and who.state == "play":
			var dive := want.normalized() if want.length() > 0.2 else Vector2(sin(who.yaw), cos(who.yaw))
			flat = dive * maxf(SLIDE * (0.7 if who.cold > 0.0 else 1.0), flat.length())
			who.slip = 0.0
			who.slide = SLIDE_TIME
			who.strikes = 0
			slid.emit(who)
		if who.slide > 0.0:
			who.slide -= delta
			if -slope.dot(flat.normalized()) > 0.18 and flat.length() > 6.0:  # downhill it goes on
				who.slide = maxf(who.slide, 0.35)
			if who.slide <= 0.0:
				who.slide = 0.0
				who.rest = SLIDE_REST
		who.belly = who.slide > 0.0 or not drives and downhill > (0.22 if who.belly else 0.42) and want.length() > 0.5 and who.state == "play"
		var ice := land.made_of(here) == FloeLand.Ground.ICE and firm > who.at.y - 0.1
		if drives:
			flat = flat.lerp(want * speed, 1.0 - exp(-(1.9 if who.human else 3.5) * delta))
		elif who.slide > 0.0:
			var fast := lerpf(speed, SLIDE, clampf(who.slide / SLIDE_TIME * 1.6, 0.0, 1.0)) + maxf(0.0, -slope.dot(flat.normalized())) * 7.0
			flat = flat.normalized().lerp(want, 1.0 - exp(-2.6 * delta)).normalized() * lerpf(flat.length(), minf(fast, 15.0), 1.0 - exp(-4.0 * delta))
		elif who.glide > 0.0:
			flat *= exp(-0.7 * delta)
		elif who.belly:
			flat = flat.lerp(want * clampf(speed + downhill * 9.0, 7.5, 13.5), 1.0 - exp(-1.8 * delta))
		else:
			flat = flat.lerp(want * speed * (1.0 + PACE * smoothstep(0.0, 1.0, who.pace)) * (1.15 if ice else 1.0), 1.0 - exp(-(2.2 if ice else 11.0) * delta))
		if slope.length() > STEEP:
			flat -= slope.normalized() * 14.0 * delta
	else:
		flat = flat.lerp(want * maxf(speed, flat.length()), 1.0 - exp(-(0.6 if who.leap else 2.6) * delta))
	if who.floor:  # belts carry along, slides make one slide, geysers throw one up
		var under := land.under(here, who.at.y)
		if not under.is_empty() and not land.map:
			if _special(who, under, delta):
				return
			if under.kind == "carousel":
				carried = (here - (under.at as Vector2)).orthogonal() * -CAROUSEL
				who.yaw -= CAROUSEL * delta
				if who.human:
					turned += CAROUSEL * delta
		if under.has("push"):
			carried = under.push
			if under.has("hub"):  # keeps to the middle of the chute
				var out_ := here - (under.hub as Vector2)
				carried += out_.normalized() * (FloeLayout.CHUTE - out_.length()) * 5.0
				flat *= exp(-6.0 * delta)
			if under.kind == "slide":
				who.belly = true
				who.yaw = lerp_angle(who.yaw, atan2(carried.x, carried.y), 1.0 - exp(-9.0 * delta))
	if who.jump and who.floor and who.state == "play":
		who.move.y = JUMP
		who.floor = false
		who.belly = false
		if who.slide > 0.0:  # a long leap out of the slide
			who.slide = 0.0
			who.rest = SLIDE_REST
		who.jumps += 1
	who.jump = false
	# across
	var to := here + (flat + carried) * delta
	if not who.human and who.glide <= 0.0:  # the others make room; the player is never pushed
		for other in fighters:
			if other != who and other.state in ["play", "down"]:
				var away := to - other.ground_at()
				if away.length() < 1.05 and absf(other.at.y - who.at.y) < 1.4:
					to += (away.normalized() if away.length() > 0.02 else Vector2.RIGHT) * minf(1.05 - away.length(), 3.0 * delta)
	to = land.keep_out(to, who.at.y, 0.95 if drives else FloeFighter.RADIUS)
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
	if who.slide > 0.0 and who.floor and to.distance_to(here) < flat.length() * delta * 0.35:  # a wall
		who.slide = 0.0
		who.rest = SLIDE_REST
	if who.glide > 0.0 and who.floor and to.distance_to(here) < flat.length() * delta * 0.4:  # the cube bounces off a wall
		flat *= -0.55
		cube_bumped.emit(who)
		if flat.length() < 2.0:
			who.glide = 0.0
	who.walked += to.distance_to(here) if who.floor else 0.0
	who.at.x = to.x
	who.at.z = to.y
	who.move.x = flat.x
	who.move.z = flat.y
	if who.slide > 0.0 or who.glide > 0.0:
		_bowl(who, flat)
	if drives:
		var fast := Vector2(flat.x, flat.y)
		if fast.length() > 1.0:
			var one := sledges[who.sledge]
			one.yaw = lerp_angle(one.yaw, atan2(fast.x, fast.y), 1.0 - exp(-7.0 * delta))
			if not who.fire:
				who.yaw = one.yaw
		if who.human and fast.length() > 6.0:
			_toss(who)
	if who.slide > 0.0:
		who.yaw = lerp_angle(who.yaw, atan2(flat.x, flat.y), 1.0 - exp(-18.0 * delta))
	elif want.length() > 0.1 and not drives and not (who.fire or who.target != null and who.human and who.fire):
		who.yaw = lerp_angle(who.yaw, atan2(want.x, want.y), 1.0 - exp(-12.0 * delta))
	elif who.fire:
		who.yaw = lerp_angle(who.yaw, atan2(who.aim.x, who.aim.z), 1.0 - exp(-16.0 * delta))
	# up and down
	if high < FloeLand.SEA - 0.45 and who.at.y <= (0.12 if drives else -0.33) and who.move.y <= 0.0:
		if not who.swims:
			who.swims = true
			who.floor = false
			who.leap = false
			splashed.emit(who)
		who.at.y = lerpf(who.at.y, -0.40 if not drives else 0.05, 1.0 - exp(-6.0 * delta))
		who.move.y = 0.0
		if drives:
			_carry(who)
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
	if drives and who.sledge >= 0:
		_carry(who)


## Somebody on the belly, or a kicked ice cube, runs into others: they fly like skittles. Nobody ever does that to the player.
func _bowl(who: FloeFighter, flat: Vector2) -> void:
	var cube := who.glide > 0.0
	if cube and flat.length() < 3.5:
		return
	var by := fighters[who.kicker] if cube else who
	for other in targets():
		if other == who or other.human or other.broad > 0.0 or other.sledge >= 0 or not enemies(by, other) or absf(other.at.y - who.at.y) > 1.1:
			continue
		var to := other.ground_at() - who.ground_at()
		if to.length() > (1.35 if cube else 1.2) or to.dot(flat) < 0.0:
			continue
		var way := (flat.normalized() + to.normalized() * 0.5).normalized()
		if other.state == "play" and other.tumble <= 0.0 and other.safe <= 0.0:
			other.tumble = TUMBLE
			other.fire = false
			other.belly = false
			other.slide = 0.0
			if not other.swims:
				other.move = Vector3(way.x * 6.0, 6.4, way.y * 6.0)
				other.floor = false
				other.leap = true
				other.jumps += 1
			who.strikes += 1
			if not cube:  # and on to the next one
				who.slide = maxf(who.slide, 0.4)
			bowled.emit(other, by, who.strikes, cube)
			_lose(other, by, CUBE_HIT if cube else BOWL)
		elif other.state == "down" and other.melt > 0.35 and other.glide <= 0.0 and other.floor and by.human:
			_kick(other, by, way * (flat.length() if cube else KICK))
			if cube:  # like billiard balls
				who.glide = 0.0
				who.move *= Vector3(0.2, 1.0, 0.2)


## An ice cube slides away over the snow.
func _kick(who: FloeFighter, by: FloeFighter, way: Vector2) -> void:
	who.glide = KICK_TIME
	who.kicker = by.index
	who.strikes = 0
	who.move = Vector3(way.x, who.move.y, way.y)
	cube_kicked.emit(who, by)


static var _heads: Dictionary = {}


## The height of the middle of the head over the feet.
static func _head(species: String) -> float:
	if _heads.is_empty():
		_heads = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/penguins.json"))
	return float(_heads[species].head_z) if _heads.has(species) else 1.2


# --- what moves on the island ---

## How fast the carousel turns, and by how much it has turned the player since the view was turned along.
const CAROUSEL := -0.9
var turned := 0.0


## Geysers, warm springs, the volcano. true = it flies already.
func _special(who: FloeFighter, under: Dictionary, delta: float) -> bool:
	match under.kind:
		"geyser", "crater":
			if who.state != "play":
				return false
			if who.sledge >= 0:
				who.move.y = BOUNCE
				who.floor = false
				who.jumps += 1
				spouted.emit(who, under.kind == "crater")
				return false
			who.state = "fall"
			who.move = Vector3(who.move.x, SPOUT * (1.12 if under.kind == "crater" else 1.0), who.move.z)
			who.at.y += 0.1
			who.floor = false
			who.belly = false
			who.glides = false
			who.fire = false
			who.jumps += 1
			spouted.emit(who, under.kind == "crater")
			return true
		"spring":
			if who.state == "play":
				who.life = minf(FloeFighter.LIFE, who.life + 16.0 * delta)
	return false


## Through the door of the slide tower and out at the top.
func _lift(who: FloeFighter) -> void:
	for one in land.lifts:
		if who.sledge < 0 and who.ground_at().distance_to(one.at) < 0.95 and absf(who.at.y - float(one.base)) < 1.0:
			who.at = one.to
			who.move = Vector3(1.0, 0, 0)
			who.yaw = PI / 2.0
			who.floor = true
			who.jumps += 1
			lifted.emit(who)


# --- sledges ---

## The sledge one can get on now, or -1.
func near_sledge(who: FloeFighter) -> int:
	if who.state != "play" or who.sledge >= 0:
		return -1
	var best := -1
	var near := BOARD
	for i in sledges.size():
		var one := sledges[i]
		var riders: Array = one.riders
		if riders.size() >= pals or not riders.is_empty() and fighters[riders[0]].team != who.team:
			continue
		var far := (one.at as Vector3).distance_to(who.at)
		if far < near:
			near = far
			best = i
	return best


func ride(who: FloeFighter, i: int) -> bool:
	if i < 0 or i != near_sledge(who):
		return false
	_sit(who, i)
	if who.seat == 0:  # friends near by jump on as well
		for one in mates(who):
			if one.state == "play" and one.sledge < 0 and not one.human and one.at.distance_to(who.at) < 12.0 and (sledges[i].riders as Array).size() < pals:
				_sit(one, i)
	return true


func _sit(who: FloeFighter, i: int) -> void:
	var one := sledges[i]
	who.sledge = i
	who.seat = (one.riders as Array).size()
	(one.riders as Array).append(who.index)
	who.belly = false
	who.swims = false
	who.leap = false
	who.move = Vector3.ZERO
	if who.seat == 0:
		who.at = one.at
		who.yaw = one.yaw
		who.floor = false
	_carry(fighters[one.riders[0]])
	rode.emit(who, true)


## When the driver leaves, everybody does.
func leave_sledge(who: FloeFighter) -> void:
	if who.sledge < 0:
		return
	var one := sledges[who.sledge]
	var leaving: Array = (one.riders as Array).duplicate() if who.seat == 0 else [who.index]
	for n: int in leaving:
		var rider := fighters[n]
		var way := Vector2(cos(float(one.yaw)), -sin(float(one.yaw))) * (1.0 if rider.seat % 2 == 0 else -1.0)
		var to := land.keep_out(rider.ground_at() + way * 1.7, rider.at.y, FloeFighter.RADIUS)
		(one.riders as Array).erase(n)
		rider.sledge = -1
		rider.seat = 0
		rider.at = Vector3(to.x, maxf(rider.at.y, land.ground(to, rider.at.y + 0.6)), to.y)
		rider.move = Vector3(way.x * 1.5, 3.5, way.y * 1.5) if rider.state == "play" else Vector3.ZERO
		rider.floor = false
		rode.emit(rider, false)


## Everybody on it sits where the seats are.
func _carry(driver: FloeFighter) -> void:
	var one := sledges[driver.sledge]
	one.at = driver.at
	var ahead := Vector3(sin(float(one.yaw)), 0, cos(float(one.yaw)))
	for n: int in one.riders:
		var rider := fighters[n]
		if rider != driver:
			rider.at = driver.at + ahead * SEATS[rider.seat].x + Vector3(0, SEATS[rider.seat].y, 0)
			rider.move = driver.move
			rider.floor = true
			rider.swims = false
			if not rider.fire:
				rider.yaw = one.yaw


## The others hop out of the way of the player.
func _toss(driver: FloeFighter) -> void:
	for other in fighters:
		if other.state == "play" and other.team != driver.team and other.sledge < 0 and other.floor and other.at.distance_to(driver.at) < 1.7:
			var way := (other.ground_at() - driver.ground_at()).normalized()
			other.move = Vector3(driver.move.x * 0.5 + way.x * 5.0, 6.5, driver.move.z * 0.5 + way.y * 5.0)
			other.floor = false
			other.leap = true
			other.jumps += 1
			bounced.emit(other)


## Empty ones stand on the snow or float.
func _wait_sledges() -> void:
	for one in sledges:
		if (one.riders as Array).is_empty():
			var at: Vector3 = one.at
			var high := maxf(land.ground(Vector2(at.x, at.z), at.y), 0.05)
			one.at = Vector3(at.x, high if high > at.y else move_toward(at.y, high, 0.25), at.z)


func _touch(who: FloeFighter, high: float) -> void:
	var hard := -who.move.y
	who.at.y = high
	for i in land.near(who.ground_at()):
		if ((land.solids[i].kind as String).begins_with("jelly") or land.solids[i].kind == "bouncy" and high < float(land.solids[i].low) + 0.6) and FloeLand._within(land.solids[i], who.ground_at(), 0.2) and absf(float(land.solids[i].top) - high) < 0.2 and who.state != "down":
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
		if who.move.y < 4.0:
			who.glides = true
			opened.emit(who)
	var want := who.want.limit_length()
	var flat := Vector2(who.move.x, who.move.z).lerp(want * (9.0 if who.glides else 12.0), 1.0 - exp(-2.2 * delta))
	who.move = Vector3(flat.x, who.move.y - 22.0 * delta if who.move.y > 0.0 else lerpf(who.move.y, -4.2 if who.glides else -11.0, 1.0 - exp(-3.0 * delta)), flat.y)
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
	if not land.lifts.is_empty() and who.floor:
		_lift(who)
	if who.swims and (land.sunk[FloeLand.cell_index(here)] > 0.5 or here.distance_to(heart) > ring + 14.0) and time > STAGES[1].x:
		_lose(who, null, (5.0 if who.human else 9.0) * delta, false)
	var other := fallen(who)
	if other and ring > 0.0 and other.at.distance_to(who.at) < 2.3 + (0.7 if who.sledge >= 0 else 0.0) and who.state == "play":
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
	var team := mates(who)
	if not team.any(func(one: FloeFighter) -> bool: return one.state == "play" and one.at.distance_to(who.at) < 3.0):
		who.helped = maxf(0.0, who.helped - delta)
	if who.melt > MELT and who.helped <= 0.0 or not team.any(func(one: FloeFighter) -> bool: return one.active() or one.state == "fly"):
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
			much *= lerpf(0.42, 1.1, level) if who.human else (0.75 if who in mates(me) else 1.0)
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
	who.slide = 0.0
	who.tumble = 0.0
	who.glide = 0.0
	leave_sledge(who)
	if by:
		by.knocked += 1
	_full(who, by)


## Full of snow: an ice cube.
func _full(who: FloeFighter, by: FloeFighter) -> void:
	var team := mates(who)
	if team.any(func(one: FloeFighter) -> bool: return one.active() or one.state == "fly"):
		who.state = "down"
		who.melt = 0.0
		who.helped = 0.0
		downed.emit(who, by)
	else:
		downed.emit(who, by)
		_leave(who)
		for other in team:
			if other.state == "down":
				_leave(other)


func _count() -> void:
	var alive := {}
	for who in fighters:
		if who.state != "out" and who.state != "down":
			alive[who.team] = true
	for who in fighters:
		if who.place == 0 and not alive.has(who.team):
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
func lead(who: FloeFighter, other: FloeFighter, higher := 0.0) -> Vector3:
	var gun: Dictionary = FloeGuns.KINDS[who.launcher()]
	var from := muzzle(who)
	var to := other.seen_from(who.at) + Vector3(0, higher, 0)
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
	if not who.fire or who.tumble > 0.0 or who.wait > 0.0 or who.reload > 0.0 or who.swims and who.sledge < 0:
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
			"left": float(gun.range) * 1.25 / float(gun.speed), "blast": float(gun.get("blast", 0.0)), "bounce": int(gun.get("bounce", 0)), "rarity": who.rarity(), "seeks": float(gun.get("seeks", 0.0))})


## Does the wind of a hair dryer blow now?
func blows(who: FloeFighter) -> bool:
	return who.state == "play" and who.fire and who.tumble <= 0.0 and who.wait <= 0.0 and who.reload <= 0.0 and not (who.swims and who.sledge < 0) and who.launcher() == "dryer"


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
		if one.seeks > 0.0:
			speed = _sniff(one, speed, delta)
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
					var ding: bool = (one.by as FloeFighter).human and not victim.belly and at.y - victim.at.y > victim.head
					if ding:
						dinged.emit(victim, at)
					_lose(victim, one.by, float(one.hurt) * (DING if ding else 1.0))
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


## A little catfish turns towards somebody it nearly flies at.
func _sniff(one: Dictionary, speed: Vector3, delta: float) -> Vector3:
	var by: FloeFighter = one.by
	var best := Vector3.ZERO
	var near := 11.0
	for other in targets():
		if other.state != "play" or other.team == by.team:
			continue
		var to := other.seen_from(by.at) - (one.at as Vector3)
		if to.length() < near and speed.angle_to(to) < 0.9:
			near = to.length()
			best = to
	if best == Vector3.ZERO:
		return speed
	var turn := minf(1.0, float(one.seeks) * delta * (1.0 if by.human else 0.4) / maxf(0.01, speed.angle_to(best)))
	return speed.normalized().slerp(best.normalized(), turn) * speed.length()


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
			var gun := FloeGuns.roll(random, 1 if random.randf() < 0.25 else 0)
			if wish and who == me:
				gun.kind = wish
			drop_loot(gun, middle + way.rotated(0.7) * 1.3)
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
		if rocket < 0.0 and not land.map and ROCKET.distance_to(heart) > ring - 4.0:
			rocket = 0.0
			rocket_started.emit()
			for solid in land.solids:
				if solid.kind == "launch_pad":
					solid.top = minf(solid.top, float(solid.low) + 1.0) if solid.r > 3.0 else solid.low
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
## The computer slides only where the snow goes on for a while.
func slides_well(who: FloeFighter, way: Vector2) -> bool:
	if who.rest > 0.0 or who.slide > 0.0 or not who.floor or who.swims or who.sledge >= 0:
		return false
	var high := who.at.y
	for i in range(1, 6):
		var at := who.ground_at() + way * 1.7 * i
		var there := land.ground(at, high)
		if not walkable(at) or not safe(at) or absf(there - high) > 0.9:
			return false
		high = there
	return true


func safe(at: Vector2) -> bool:
	var i := FloeLand.cell_index(at)
	return land.sunk[i] <= 0.0 and trembles(i) <= 0.0 and at.distance_to(heart) < maxf(ring, 6.0)
