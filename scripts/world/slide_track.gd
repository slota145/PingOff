class_name SlideTrack
extends Node3D
## The belly slide: an endless winding bed of ice between snowy banks, different every time. It grows in front of the penguin and
## disappears behind it (follow). A place on it is s (metres down the track), u (metres to the right of the middle) and h (height
## above the ice). The track runs towards -Z. What it looks like: SlideTheme, another one behind every gate.

## Half of the ice as the climates know it; the endless slide is wider (ROAD).
const HALF := 2.6
const ROAD := 3.7
## Turns like those of a bobsled track: how far the way swings, and how high its outer edge climbs.
const SWING := 11.0
const BANK := 2.5
## The hill at the start.
const START := 48.0
## An ice gate stands every so many metres; behind each it gets harder.
const LEVEL := 324.0
## How far ahead the track is ready (the fog hides the rest), and how much stays behind.
const AHEAD := 190.0
const BEHIND := 16.0
const SCENE := 48.0
const SECTION := 27.0
## The snow ramp, the same as in tools/blender/slide.py.
const RAMP_LONG := 4.5
const RAMP_HIGH := 1.1
const RAMP_HALF := 1.3
## Speed upwards at the end of a ramp.
const LAUNCH := 4.2
const GRAVITY := 9.0
const PIECE := 24.0
const STEEP := preload("res://scripts/world/slide/moments/steep.gd")
const ABYSS := preload("res://scripts/world/slide/moments/abyss.gd")
## What waits on the way, by level; the last list serves all the further levels.
const KINDS: Array[Array] = [
	["coins", "wave", "ramp", "boost", "snowman", "snowman"],
	["wave", "ramp", "boost", "snowman", "gate", "slalom"],
	["ramp", "boost", "gate", "slalom", "skater", "wall"],
	["ramp", "boost", "slalom", "skater", "wall", "skaters", "gate"],
]

## From the workshop, set before build(): how often powers come (0..3).
var luck := 0
## So many coins of a hundred are worth five.
var rich := 0.0
## Metres a second more, from the workshop: a little at once, all of it farther down (pace). The faster, the rarer the snowmen.
var quick := 0.0
var _busy := 0.0
var _last_man := 0.0
## Powers that may wait on the way (Catalog.POWERS), set before build().
var powers: Array[String] = []
## Things to meet, ordered by s: {kind, s, u, h, worth, node}. Kinds: coin, snowman, ramp, boost, heart, magnet, turbo, hole.
## A snowman with "skate" glides from side to side.
var items: Array[Dictionary] = []
## Where the audience stands: {s, u}, ordered by s.
var seats: Array[Dictionary] = []
## Half of the width of the ice: set it before build().
var half := ROAD
## Wide turns with high banks; the race has its own flat ice. Set it before build().
var bob := true
## The climates, one after another; the first one again after the last. Set them before build().
var themes: Array[SlideTheme] = []
var random := RandomNumberGenerator.new()
## So many climates are loaded or being loaded.
var _fetched := 1
var _phase := Vector3.ZERO
var _ramps: Array[Dictionary] = []
var _look: ShaderMaterial
var _spot: PlaneMesh
var _bag: Array = []
var _next_powers: Array[String] = []
## Metres between two ice holes at least, and where the next one may be.
const HOLES := 480.0
var _dry_to := 0.0
## Stretches left until the next power.
var _wait := 1
var _bubble: SphereMesh
## How far each thing is ready.
var _planned := START
var _planted := -20.0
var _laid := -14.0
var _fence_at := 16.0
var _fence_side := 1.0
## Pieces of land being counted on other threads: {task, from, box}.
var _coming: Array[Dictionary] = []
## Meshes of a climate being counted on other threads (grow): {task, node, box}.
var _growing: Array[Dictionary] = []
## Everything built, to throw away behind the penguin: {to, node}.
var _built: Array[Dictionary] = []


## The great moments (SlideMoment), one in every climate: {kind, from, to, side, before = so many metres without bends until then}. Counted once
## in build(), because other threads read them.
const KINDS_GREAT: Array[String] = ["loop", "steep", "spring", "tunnel", "funnel", "abyss", "cannon", "chase"]
## Where each begins and ends, metres of its climate.
const GREAT: Dictionary[String, Vector2] = {"loop": Vector2(245, 293), "spring": Vector2(245, 309), "tunnel": Vector2(237, 309), "steep": Vector2(191, 309),
		"funnel": Vector2(207, 309), "abyss": Vector2(195, 309), "cannon": Vector2(197, 309), "chase": Vector2(191, 309), "fork": Vector2(173, 309)}
## The bends die down before it and wake up after it.
const CALM := Vector2(48, 40)
const STILL := 3.0
## Only this one: for tests and pictures.
static var only := ""
var spots: Array[Dictionary] = []
## Those that are built now.
var moments: Array[SlideMoment] = []


## Level at a place, from 0.
static func level(s: float) -> int:
	return maxi(0, int((s - START) / LEVEL))


## The place of the gate that opens a level (1, 2, ...).
static func gate(number: int) -> float:
	return START + number * LEVEL


## How fast things fall at a place: in space a jump is long.
func gravity(s: float) -> float:
	return GRAVITY * theme_at(s).weight


## Usual speed at a place: faster and faster, up to a limit a child can still steer at.
static func speed_at(s: float) -> float:
	return minf(10.0 + maxf(0.0, s - 40.0) * 0.0075, 24.0)


## The same with what the workshop adds: the beginning stays calm.
func pace(s: float) -> float:
	return speed_at(s) + quick * lerpf(0.35, 1.0, smoothstep(0.0, 1200.0, s))


func build(track_seed: int) -> void:
	random.seed = track_seed
	_phase = Vector3(random.randf(), random.randf(), random.randf()) * TAU
	_look = ShaderMaterial.new()
	_look.shader = load("res://assets/shaders/slide.gdshader")
	_look.set_shader_parameter("bands", float(bob))
	_spot = _shadow_mesh(0.34)
	if themes.is_empty():
		for id in SlideTheme.ORDER:
			themes.append(SlideTheme.make(id))
	if bob:
		_choose_moments(track_seed)
	theme_at(0.0).enter(self, _planted, true)
	# coins from the first moment, so that it is clear what to do
	for i in 5:
		_add("coin", 20.0 + i * 3.0, 0.0)
	follow(0.0)


## The land is counted on other threads: they have to finish first.
func _exit_tree() -> void:
	for piece in _coming:
		WorkerThreadPool.wait_for_task_completion(piece.task)
	_coming.clear()
	for piece in _growing:
		WorkerThreadPool.wait_for_task_completion(piece.task)
	_growing.clear()


## Loads the climates in the background, one after another in the order of the way: all at once they kept every worker thread busy, and a phone
## that had to make a new shader at that moment stood still for ever (see ShaderWarm).
func _fetch() -> void:
	if _fetched >= themes.size() or _fetched > 0 and themes[_fetched - 1].loading():
		return
	themes[_fetched].prepare(bob)
	_fetched += 1


## Makes the track ahead of the penguin and throws away what it has passed.
func follow(s: float) -> void:
	_fetch()
	_raise(s)
	while _planned < s + AHEAD:
		_section_plan(_planned)
		if quick > 0.0:
			_thin_out(_planned)
		_planned += SECTION
	while _planted < s + AHEAD:
		var to := minf(_planted + SCENE, border(_planted))
		theme_at(_planted).scenery(self, _planted, to)
		var spot := spot_at(_planted)
		if spot:
			seats = seats.filter(func(seat_: Dictionary) -> bool: return seat_.s < spot.from - 2.0 or seat_.s > spot.to + 1.0)
		if bob:
			_signs(_planted, to)
		_planted = to
		if theme_at(to) != theme_at(to - 0.1):
			theme_at(to - 0.1).leave(self, to)
			theme_at(to).enter(self, to, false)
		elif border(to - 0.1) == to:  # a gate without a new climate
			arch(theme_at(to), to)
	while _laid < s + AHEAD:
		var box: Array = []
		_coming.append({"task": WorkerThreadPool.add_task(_land.bind(_laid, box)), "from": _laid, "box": box})
		_laid += PIECE
	while not _coming.is_empty():
		var piece := _coming[0]
		# near pieces are needed now, the far ones may take their time
		if not WorkerThreadPool.is_task_completed(piece.task) and float(piece.from) > s + 110.0:
			break
		WorkerThreadPool.wait_for_task_completion(piece.task)
		_lay(piece.from, piece.box[0])
		_coming.pop_front()
	for piece: Dictionary in _growing.duplicate():
		if WorkerThreadPool.is_task_completed(piece.task) or float(piece.from) < s + 110.0:
			WorkerThreadPool.wait_for_task_completion(piece.task)
			_growing.erase(piece)
			if is_instance_valid(piece.node) and not (piece.box as Array).is_empty():
				((piece.node as MeshInstance3D).mesh as ArrayMesh).add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, piece.box[0])
				((piece.node as MeshInstance3D).mesh as ArrayMesh).surface_set_material(0, piece.look)
	while not items.is_empty() and float(items[0].s) < s - BEHIND:
		var old: Dictionary = items.pop_front()
		if is_instance_valid(old.node):
			(old.node as Node).queue_free()
	while not _built.is_empty() and float(_built[0].to) < s - BEHIND:
		(_built.pop_front().node as Node).queue_free()
	while seats.size() > 1 and float(seats[0].s) < s - BEHIND:
		seats.pop_front()
	while not _ramps.is_empty() and float(_ramps[0].s) < s - BEHIND:
		_ramps.pop_front()


## Takes everything off the ice, so that the penguin can stop there.
func clear(from: float, to: float) -> void:
	for item in items:
		if item.s > from and item.s < to:
			item["met"] = true
			if is_instance_valid(item.node):
				(item.node as Node3D).hide()
	_ramps = _ramps.filter(func(ramp: Dictionary) -> bool: return ramp.s + RAMP_LONG < from or ramp.s > to)


func model(thing: String) -> Mesh:
	return SlideTheme.common()[thing]


# --- the climates ---

func theme_at(s: float) -> SlideTheme:
	return themes[level(s) % themes.size()]


## Where the climate of this place ends.
func border(s: float) -> float:
	return gate(level(s) + 1)


## A colour of the land: near a gate the climates run into each other.
func _tint(s: float, what: StringName) -> Color:
	var here: Color = theme_at(s).get(what)
	var end := border(s)
	var other := theme_at(end + 0.1)
	if s > end - 4.0:
		return here.lerp(other.get(what), (s - end + 4.0) / 8.0)
	var begin := end - LEVEL
	if s < begin + 4.0 and level(s) > 0:
		return (theme_at(begin - 0.1).get(what) as Color).lerp(here, (s - begin + 4.0) / 8.0)
	return here


# --- the shape ---

func _bend(s: float) -> float:
	if bob:
		var way := _awake(s)
		return (SWING * _swings(way) + 0.6 * sin(way / 10.5 + _phase.y)) * smoothstep(8.0, 45.0, s)
	var calm := smoothstep(8.0, 45.0, s)
	return (6.5 * sin(s / 24.0 + _phase.x) + 2.0 * sin(s / 10.5 + _phase.y)) * calm


## The big turns, some of them long and some short.
func _swing(s: float) -> float:
	return SWING * _swings(_awake(s))


func _swings(way: float) -> float:
	return sin(way / 26.0 + 0.6 * sin(way / 71.0 + _phase.z) + _phase.x)


## How strong the turn is here: 0 = straight on, 1 = the ice climbs up on the right (a turn to the left), -1 = on the left.
func lean(s: float) -> float:
	if not bob or s < 46.0:
		return 0.0
	var turn := (2.0 * _swing(s) - _swing(s - 3.0) - _swing(s + 3.0)) / 9.0
	return signf(turn) * smoothstep(0.004, 0.017, absf(turn)) * smoothstep(46.0, 66.0, s)


## Height of the ice at a place across it: a bit higher at its edges, and much higher at the outer side of a turn (lean).
func _bowl(u: float, turn := 0.0) -> float:
	var across := clampf(u / half, -1.0, 1.0)
	var high := 0.304 * across * across
	if turn != 0.0:
		var up := (across * signf(turn) + 0.35) / 1.35
		if up > 0.0:
			high += BANK * absf(turn) * pow(up, 2.2)
	return high


## How much the ice leans to the side at a place: positive = it goes up to the right.
func tilt(s: float, u: float) -> float:
	if not bob:
		return 0.0
	var turn := lean(s)
	var at := clampf(u, 0.15 - half, half - 0.15)
	return atan((_bowl(at + 0.15, turn) - _bowl(at - 0.15, turn)) / 0.3)


## Turns something that stands upright so that it stands on the leaning ice.
func leaning(s: float, u: float) -> Basis:
	var a := heading(s)
	return Basis(Vector3(-sin(a), 0, cos(a)), tilt(s, u))


## Half of the width of the ice at a place.
func half_at(_s: float) -> float:
	return half


func heading(s: float) -> float:
	return atan((_bend(s + 0.5) - _bend(s - 0.5)))


func _rise(s: float) -> float:
	var calm := smoothstep(35.0, 60.0, s)
	return 6.0 * (1.0 - smoothstep(4.0, START, s)) + 0.45 * (1.0 + sin(_awake(s) / 8.5 + _phase.z)) * calm + _hill(s)


## The place in the world; h is counted from the ice: away from it near the ground, straight up in the air.
func place(s: float, u: float, h := 0.0) -> Vector3:
	var a := heading(s)
	var turn := lean(s)
	var high := _bowl(u, turn) + h
	if turn != 0.0 and h > 0.0 and h < 2.5 and absf(u) <= half:
		var side := tilt(s, u)
		var part := h * (1.0 - smoothstep(0.7, 2.5, h))
		u -= sin(side) * part
		high -= (1.0 - cos(side)) * part
	return Vector3(_bend(s) + u * cos(a), _rise(s) + high, -s + u * sin(a))


## Height of the snow ramps above the ice.
func ramp_height(s: float, u: float) -> float:
	for ramp in _ramps:
		var t: float = (s - float(ramp.s)) / RAMP_LONG
		if t >= 0.0 and t <= 1.0:
			var side := absf(u - float(ramp.u))
			return RAMP_HIGH * pow(t, 1.5) * (1.0 - smoothstep(RAMP_HALF, RAMP_HALF + 0.35, side))
	return 0.0


## How steep the ice is: metres up for every metre down the track.
func slope(s: float) -> float:
	return _rise(s + 0.5) - _rise(s - 0.5)


# --- what is on the way ---

func _add(kind: String, s: float, u: float, h := 0.0, worth := 1, skate := 0.0) -> Dictionary:
	if kind == "coin" and worth == 1 and rich > 0.0 and random.randf() * 100.0 < rich:
		worth = 5
	var item := {"kind": kind, "s": s, "u": u, "h": h, "worth": worth}
	if skate > 0.0:
		item["skate"] = skate
		item["phase"] = random.randf() * TAU
	# always in order
	var at := items.size()
	while at > 0 and float(items[at - 1].s) > s:
		at -= 1
	items.insert(at, item)
	_put(item)
	return item


## One stretch of the way, SECTION metres long.
func _section_plan(s: float) -> void:
	var hard := level(s)
	# no traps in the gates, but coins, and a heart just behind
	var next := gate(level(s + SECTION - 1.0))
	if next >= s and next > START:
		for k in 4:
			_add("coin", next - 3.0 + k * 2.4, 0.0)
		_add("heart", next + 9.0, 1.3 if random.randf() < 0.5 else -1.3)
		return
	var spot := spot_at(s)
	if spot and s + SECTION > spot.from - 3.0 and s < spot.to:
		_wait -= 1  # a power comes all the sooner afterwards
		return
	var turn := lean(s + 12.0)
	_wait -= 1
	if _wait < 0 and not powers.is_empty():
		_wait = random.randi_range(3, 4) if luck == 0 else random.randi_range(mini(3, 4 - luck), 4 - luck)
		if _power(s):
			return
	if _bag.is_empty():
		_bag = (KINDS[mini(hard, KINDS.size() - 1)] as Array).duplicate()
		for k in range(_bag.size() - 1, 0, -1):
			var other := random.randi_range(0, k)
			var kept: String = _bag[k]
			_bag[k] = _bag[other]
			_bag[other] = kept
	var side := -1.0 if random.randf() < 0.5 else 1.0
	var what: String = _bag.pop_back()
	if absf(turn) > 0.8 or absf(turn) > 0.5 and what in ["ramp", "boost", "wall"]:
		_high(s, signf(turn), hard)
		return
	var w := half / HALF
	match what:
		"coins":
			for k in 6:
				_add("coin", s + 3.0 + k * 2.4, side * w * (1.7 - k * 0.45))
		"wave":
			for k in 8:
				_add("coin", s + 2.0 + k * 2.4, side * w * 1.7 * sin(k * 0.8))
		"ramp":
			_ramp(s, side * 1.1, random.randf() < 0.4)
		"boost":
			_add("boost", s + 4.0, side * 1.2)
			for k in 5:
				_add("coin", s + 7.5 + k * 2.6, side * 1.2)
			if hard > 0:  # in turbo a snowman is only a joke
				_add("snowman", s + 21.5, side * 1.2)
		"snowman":  # near the middle: staying there all the time is no way to win
			_add("snowman", s + 10.0, side * 0.6)
			for k in 5:
				_add("coin", s + 5.5 + k * 2.2, -side * 1.35)
		"gate":
			_add("snowman", s + 9.0, -1.8 * w)
			_add("snowman", s + 9.0, 1.8 * w)
			for k in 5:
				_add("coin", s + 4.6 + k * 2.2, 0.0)
		"slalom":
			for k in 2:
				var way := side if k == 0 else -side
				_add("snowman", s + 5.0 + k * 12.5, way * 0.9)
				for i in 2:
					_add("coin", s + 4.0 + k * 12.5 + i * 2.2, -way * 1.9)
		"wall":  # half of the track is closed
			_add("snowman", s + 11.0, side * 0.55)
			_add("snowman", s + 11.0, side * 1.95)
			if half > 3.0:
				_add("snowman", s + 11.0, side * 3.2)
			for k in 4:
				_add("coin", s + 7.5 + k * 2.2, -side * 1.55)
		"skater":
			_add("snowman", s + 12.0, 0.0, 0.0, 1, 1.5 * w)
			for k in 4:
				_add("coin", s + 16.0 + k * 2.2, side * 1.2)
		"skaters":
			_add("snowman", s + 6.0, 0.0, 0.0, 1, 1.4 * w)
			_add("snowman", s + 20.0, 0.0, 0.0, 1, 1.7 * w)
			for k in 3:
				_add("coin", s + 10.5 + k * 2.2, side * 0.8)


## Who is faster needs the same time to get out of the way: fewer stretches have snowmen, and only one row of them each.
func _thin_out(s: float) -> void:
	var here := items.filter(func(item: Dictionary) -> bool: return item.kind == "snowman" and float(item.s) >= s)
	if here.is_empty():
		return
	var share := speed_at(s) / pace(s)
	_busy += share
	var stay := _busy >= 1.0 and float(here[0].s) - _last_man > 0.9 * pace(s)
	if stay:
		_busy -= 1.0
		_last_man = here[0].s
	for item: Dictionary in here:
		if not stay or share < 0.85 and float(item.s) > float(here[0].s) + 1.0:
			items.erase(item)
			(item.node as Node).queue_free()


## A turn: a row of coins climbs up the bank and comes down again; later a snowman stands at the bottom, where there is nothing to win.
func _high(s: float, side: float, hard: int) -> void:
	var great := random.randf() < 0.3
	for k in 9:
		var up := sin(PI * (k + 0.5) / 9.0)
		_add("coin", s + 1.5 + k * 2.6, side * lerpf(0.6, half - 0.75, up), 0.0, 5 if great and k == 4 else 1)
	if hard > 0:
		_add("snowman", s + 13.0, -side * random.randf_range(0.6, 1.8))


## No holes before this place: the penguin has just come out of the water.
func no_holes(to: float) -> void:
	_dry_to = maxf(_dry_to, to)
	for item in items.duplicate():
		if item.kind == "hole" and float(item.s) < to:
			items.erase(item)
			(item.node as Node).queue_free()


## A row of coins shows the way to a power. Each comes once before any comes again, only the hole has to wait for its time.
## False = nothing can be here yet.
func _power(s: float) -> bool:
	if _next_powers.is_empty():
		_next_powers = powers.duplicate()
	var water := "hole" in _next_powers and s >= _dry_to and not theme_at(s).dry and not theme_at(s + 200.0).dry
	if water and absf(lean(s + 12.5)) >= 0.4:  # not in a turn: a bit farther on
		_wait = 0
		return false
	var able := _next_powers.filter(func(power: String) -> bool: return power != "hole" or water)
	if able.is_empty():  # only the hole is left, or it would lie in a turn
		_next_powers.append_array(powers.filter(func(power: String) -> bool: return power != "hole"))
		able = _next_powers.filter(func(power: String) -> bool: return power != "hole")
	if able.is_empty():
		return false
	var what: String = able[random.randi_range(0, able.size() - 1)]
	if "hole" in able and random.randf() < 0.6:  # few lands have water: a swim comes first there
		what = "hole"
	_next_powers.erase(what)
	if what == "hole":
		_dry_to = s + HOLES
	var side := -1.0 if random.randf() < 0.5 else 1.0
	for k in 4:
		_add("coin", s + 2.0 + k * 2.4, side * (0.2 + k * 0.25))
	_add(what, s + 12.5, side * 1.1)
	if what != "hole":
		for k in 4:
			_add("coin", s + 16.5 + k * 2.4, side * (0.8 - k * 0.6))
	return true


## A ramp with two coins on it and an arc of coins in the air; sometimes a great one on the top.
func _ramp(s: float, u: float, great: bool) -> void:
	_ramps.append({"s": s, "u": u})
	_add("ramp", s, u)
	for k in 2:
		_add("coin", s + 1.6 + k * 1.8, u, RAMP_HIGH * pow((1.6 + k * 1.8) / RAMP_LONG, 1.5))
	var fall := gravity(s)
	for k in 5:
		var t := (0.16 + k * 0.18) * GRAVITY / fall
		var top := great and k == 2
		_add("coin", s + RAMP_LONG + pace(s) * t, u, RAMP_HIGH + LAUNCH * t - fall / 2.0 * t * t, 5 if top else 1)


## Where a skating snowman is now.
func skate(item: Dictionary, time: float) -> void:
	item.u = float(item.skate) * sin(time * 1.5 + float(item.phase))
	(item.node as Node3D).position = place(item.s, item.u)
	(item.node as Node3D).rotation.z = tilt(item.s, item.u) - 0.16 * cos(time * 1.5 + float(item.phase))


func _put(item: Dictionary) -> void:
	var floats: bool = item.kind in ["coin", "heart", "magnet", "turbo"] or item.kind in SlideTheme.NEW_POWERS
	var node := MeshInstance3D.new()
	node.mesh = SlideTheme.power_model("T_" + item.kind) if item.kind in SlideTheme.NEW_POWERS else theme_at(item.s).mesh((item.kind as String).capitalize())
	node.position = place(item.s, item.u, float(item.h) + (0.55 if floats else 0.0))
	node.rotation = Vector3(atan(slope(item.s)) if item.kind in ["ramp", "boost", "hole"] else 0.0, -heading(item.s), 0)
	if bob:
		node.rotation.z = tilt(item.s, item.u)
	elif item.kind in ["boost", "hole"]:
		node.rotation.z = 0.09 * float(item.u)
	node.visibility_range_end = 75.0 * clampf(pace(item.s) / 21.0, 1.0, 1.4)
	add_child(node)
	item["node"] = node
	if floats:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var power: bool = item.kind in ["magnet", "turbo"] or item.kind in SlideTheme.NEW_POWERS
		node.scale = Vector3.ONE * (1.5 if power else 2.1 if int(item.worth) > 1 else 1.3)
		if power:
			node.position.y += 0.35
			var bubble := MeshInstance3D.new()
			bubble.mesh = _shine()
			node.add_child(bubble)
		var spot := MeshInstance3D.new()
		spot.mesh = _spot
		spot.position = Vector3(0, (-0.51 - float(item.h) + ramp_height(item.s, item.u)) / node.scale.y, 0)
		spot.visibility_range_end = 45.0
		node.add_child(spot)


## The soap bubble round a power.
func _shine() -> SphereMesh:
	if _bubble == null:
		_bubble = SphereMesh.new()
		_bubble.radius = 0.60
		_bubble.height = 1.20
		_bubble.radial_segments = 24
		_bubble.rings = 12
		var look := StandardMaterial3D.new()
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		look.albedo_color = Color(0.75, 0.95, 1.0, 0.22)
		look.roughness = 0.05
		look.rim_enabled = true
		look.rim = 1.0
		look.rim_tint = 0.2
		_bubble.material = look
	return _bubble


## A soft round spot under things in the air.
static func _shadow_mesh(radius: float) -> PlaneMesh:
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color(0.10, 0.25, 0.45, 0.42), Color(0.10, 0.25, 0.45, 0.0)])
	var round_ := GradientTexture2D.new()
	round_.gradient = fade
	round_.fill = GradientTexture2D.FILL_RADIAL
	round_.fill_from = Vector2(0.5, 0.5)
	round_.fill_to = Vector2(1.0, 0.5)
	var look := StandardMaterial3D.new()
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_texture = round_
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(radius, radius) * 2.0
	mesh.material = look
	return mesh


# --- the land ---

## Width of the land on one side: the coast winds too.
func shore(s: float, side: float) -> float:
	var coast := _land_at(s) + half_at(s) - HALF + 2.2 * sin(s / 13.0 + side * 2.0 + _phase.y) + 1.2 * sin(s / 5.3 + side)
	var closer := _closer(s)
	return coast if closer <= 0.0 else maxf(coast - closer, half_at(s) + 5.5)


## Width of the land of the climates, which run into each other near a gate.
func _land_at(s: float) -> float:
	var here := theme_at(s).land
	var end := border(s)
	if s > end - 4.0:
		return lerpf(here, theme_at(end + 0.1).land, (s - end + 4.0) / 8.0)
	var begin := end - LEVEL
	if s < begin + 4.0 and level(s) > 0:
		return lerpf(theme_at(begin - 0.1).land, here, (s - begin + 4.0) / 8.0)
	return here


## How much closer the sea is in the climate of this place; it changes slowly at the gates, and the hill at the start is always wide.
func _closer(s: float) -> float:
	var here := theme_at(s).closer
	var end := border(s)
	var begin := end - LEVEL
	if s > end - 20.0:
		here = lerpf(here, theme_at(end + 0.1).closer, (s - end + 20.0) / 40.0)
	elif s < begin + 20.0 and level(s) > 0:
		here = lerpf(theme_at(begin - 0.1).closer, here, (s - begin + 20.0) / 40.0)
	return here * smoothstep(START, START + 25.0, s)


## The cross-section: [u, height above the middle of the ice, colour, is it ice].
func _section(s: float) -> Array[Array]:
	var snow := _tint(s, &"snow")
	var ground := _tint(s, &"ground")
	var bed := _tint(s, &"bed")
	var wall := _tint(s, &"wall")
	if bob:
		return _bob_section(s, snow, ground, bed, wall)
	var wide := half_at(s)
	var row: Array[Array] = []
	var slope_: Array[Array] = []
	for side: float in [-1.0, 1.0]:
		var edge := 0.10 * sin(s * 0.9 + side) + 0.06 * sin(s * 2.1 + side * 3.0)
		var bank := 0.92 + 0.10 * sin(s * 0.5 + side * 2.0)
		var coast := shore(s, side)
		var hill := 0.45 * sin(s * 0.11 + side * 1.7 + _phase.z)
		slope_ = [
			[wide, 0.30, bed, 1.0], [wide, 0.30, wall, 0.6], [wide + 0.12, bank - 0.22, wall, 0.6],
			[wide + 0.04 + edge, bank - 0.14, snow, 0.0], [wide + 0.28 + edge, bank, snow, 0.0], [wide + 0.9, bank + 0.06, snow, 0.0],
			[wide + 2.4, bank + 0.05, ground, 0.0], [minf(wide + 5.4, coast - 2.05), bank + 0.25 + hill, ground, 0.0], [coast - 2.0, 0.75 + hill * 0.6, ground, 0.0],
			[coast, 0.25, ground, 0.0], [coast + 0.25, 0.0, wall, 0.3], [coast + 0.6, -3.0, wall, 0.3]]
		if side < 0:
			slope_.reverse()
			for column in slope_:
				row.append([-float(column[0]), column[1], column[2], column[3]])
			for i in range(-3, 4):
				var u := i * 0.29 * wide
				row.append([u, 0.304 * pow(u / wide, 2.0), bed, 1.0])
		else:
			row.append_array(slope_)
	return row


## The bobsled track: concave ice, a wall, a soft painted edge (ice = -1) and snow that slopes down behind it.
func _bob_section(s: float, snow: Color, ground: Color, bed: Color, wall: Color) -> Array[Array]:
	var trim := _tint(s, &"trim")
	var turn := lean(s)
	var floats := theme_at(s).floats
	var low := _low(s)
	var row: Array[Array] = []
	for side: float in [-1.0, 1.0]:
		var top := _bowl(half * side, turn)
		var edge := 0.12 * sin(s * 0.9 + side) + 0.06 * sin(s * 2.1 + side * 3.0)
		var coast := shore(s, side)
		var hill := 0.45 * sin(s * 0.11 + side * 1.7 + _phase.z)
		var land := minf(half + 5.4, coast - 2.05)
		var columns: Array[Array] = [
			[half, top, wall, 0.6], [half + 0.10, top + 0.34, wall, 0.6],
			[half + 0.10, top + 0.34, trim, -1.0], [half + 0.13, top + 0.50, trim, -1.0], [half + 0.26, top + 0.58, trim, -1.0], [half + 0.40, top + 0.50, trim, -1.0], [half + 0.44, top + 0.36, trim, -1.0],
			[half + 0.44, top + 0.42 + edge * 0.5, snow, 0.0], [half + 0.75, top + 0.60 + edge, snow, 0.0], [half + 1.9, top * 0.94 + 0.62, snow, 0.0],
			[half + 3.4, top * 0.62 + 0.75, ground, 0.0], [land, top * 0.22 + 1.05 + hill, ground, 0.0], [coast - 2.0, 0.75 + hill * 0.6, ground, 0.0],
			[coast, 0.25, ground, 0.0], [coast + 0.25, 0.0, wall, 0.3], [coast + 0.6, -3.0, wall, 0.3]]
		if low > 2.0:  # the abyss
			for k in range(columns.size() - 3, columns.size()):
				columns[k][1] = float(columns[k][1]) - low
		if low > 0.0:  # a great moment has ice of its own above
			for k in 7:
				columns[k] = [columns[k][0], float(columns[k][1]) - low, snow, 0.0]
			for k in range(7, columns.size() - 3):
				columns[k][1] = float(columns[k][1]) - low
		if floats:  # the edge curls under the way
			var down := low if low > 2.0 else 0.0
			columns[-2] = [coast + 0.15, -0.35 - down, wall, 0.6]
			columns[-1] = [coast - 1.5, -2.2 - down, wall, 0.6]
		elif theme_at(s).dry:
			for k in [-2, -1]:
				columns[k][2] = theme_at(s).rim
				columns[k][3] = 0.0
		if side < 0.0:
			columns.reverse()
			for column in columns:
				row.append([-float(column[0]), column[1], column[2], column[3]])
			for i in range(-6, 7):
				var u := i / 6.0 * half
				row.append([u, _bowl(u, turn) - low, snow if low > 0.0 else bed, 0.0 if low > 0.0 else 1.0])
		else:
			row.append_array(columns)
	return row


## The land far from the track goes down to the sea.
func _sinks(s: float, u: float) -> float:
	var far := half_at(s) - HALF
	var hill := _hill(s)
	return (_rise(s) - hill) * smoothstep(9.0 + far, 15.0 + far, absf(u)) * 0.8 + (hill * smoothstep(half + 2.2, shore(s, signf(u)) - 0.5, absf(u)) if hill > 0.0 else 0.0)


## Counts one piece of land (on another thread) and puts its arrays into the box.
func _land(from: float, box: Array) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_custom_format(0, SurfaceTool.CUSTOM_RGBA8_UNORM)
	var rows := int(PIECE)
	var width := 0
	# one row more at both ends, only for the normals: no seams between the pieces
	for j in range(-1, rows + 2):
		var s := maxf(from + j, -14.0)
		var drop := 7.0 * (1.0 - smoothstep(-14.0, -11.0, s))
		var row := _section(s)
		width = row.size()
		var theme := theme_at(s)
		var a := heading(s)
		var middle := Vector3(_bend(s), _rise(s) - drop, -s)
		for column in row:
			var u: float = column[0]
			var color: Color = column[2]
			tool.set_color(Color(color.r, color.g, color.b, maxf(0.0, float(column[3]))))
			tool.set_uv(Vector2(u, s))
			var shine := theme.glow(self, s, u)
			tool.set_custom(0, Color(shine.r, shine.g, shine.b, 1.0 if float(column[3]) < 0.0 else 0.0))  # alpha: the painted edge
			var high: float = float(column[1]) - _sinks(s, u)
			tool.add_vertex(middle + Vector3(u * cos(a), high, u * sin(a)))
	for j in rows + 2:
		for i in width - 1:
			var p := j * width + i
			for k: int in [p, p + width, p + 1, p + 1, p + width, p + width + 1]:
				tool.add_index(k)
	tool.generate_normals()
	var arrays := tool.commit_to_arrays()
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	arrays[Mesh.ARRAY_INDEX] = index.slice((width - 1) * 6, index.size() - (width - 1) * 6)
	box.append(arrays)


func _lay(from: float, arrays: Array) -> void:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, _look)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	keep(node, from + PIECE)


## Something built beside the track: thrown away when the penguin is past "to".
## anywhere = it belongs to a great moment, so it cannot be in its way.
func keep(node: Node3D, to: float, anywhere := false) -> void:
	if not anywhere and node.position != Vector3.ZERO and not node is MultiMeshInstance3D and _in_the_way(node.position):
		node.hide()
	add_child(node)
	var at := _built.size()
	while at > 0 and float(_built[at - 1].to) > to:
		at -= 1
	_built.insert(at, {"to": to, "node": node})


## A big mesh that follows the bends, counted on another thread: work(box, ...) puts the arrays of a mesh (triangles) into the box.
## It may only read the shape of the track (place, heading, snow_level...), never random, nodes or items.
func grow(work: Callable, from: float, to: float, look: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = ArrayMesh.new()
	var box: Array = []
	_growing.append({"task": WorkerThreadPool.add_task(work.bind(box)), "from": from, "node": node, "box": box, "look": look})
	keep(node, to)
	return node


# --- the great moments ---

## Another one in every climate, each of them once before any comes again.
func _choose_moments(track_seed: int) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = track_seed + 77
	var bag: Array[String] = []
	var before := 0.0
	for n in 80:
		var allowed := func(kind: String) -> bool: return kind in themes[n % themes.size()].moments
		if bag.filter(allowed).is_empty():
			bag.append_array(KINDS_GREAT)
		var able := bag.filter(allowed)
		var last: String = spots[-1].kind if n > 0 else ""
		able.erase(last)
		if able.is_empty():
			bag.append_array(KINDS_GREAT)
			able = bag.filter(func(kind: String) -> bool: return allowed.call(kind) and kind != last)
		var kind: String = able[dice.randi_range(0, able.size() - 1)]
		# every other climate has a fork; the next time round it is the other half of them
		if only != "":
			kind = only
		elif (n + n / themes.size()) % 2 == 0 and last != "fork":
			kind = "fork"
		bag.erase(kind)
		var begin := START + n * LEVEL
		spots.append({"kind": kind, "from": begin + GREAT[kind].x, "to": begin + GREAT[kind].y, "side": 1.0 if dice.randf() < 0.5 else -1.0, "before": before})
		before += GREAT[kind].y - GREAT[kind].x + (CALM.x + CALM.y) / 2.0 + 2.0 * STILL


## The great moment of this climate, or {}.
func spot_at(s: float) -> Dictionary:
	var n := level(s)
	return spots[n] if n < spots.size() else {}


## The metres that count for the bends: they stand still in a great moment, so the way is straight there.
func _awake(s: float) -> float:
	if spots.is_empty():
		return s
	var n := mini(level(s), spots.size() - 1)
	return s - float(spots[n].before) - _asleep(spots[n], s) + (_asleep(spots[n - 1], INF) - _asleep(spots[n - 1], s) if n > 0 else 0.0)


static func _asleep(spot: Dictionary, s: float) -> float:
	var from := float(spot.from) - STILL
	var to := float(spot.to) + STILL
	var a := clampf((s - from) / CALM.x + 1.0, 0.0, 1.0)
	var b := clampf((s - to) / CALM.y, 0.0, 1.0)
	return CALM.x * (a * a * a - a * a * a * a / 2.0) + clampf(s - from, 0.0, to - from) + CALM.y * (b - b * b * b + b * b * b * b / 2.0)


## Is there a great moment above who swims here?
func under_moment(s: float) -> bool:
	var spot := spot_at(s)
	return not spot.is_empty() and s > spot.from - 8.0 and s < spot.to + 2.0


## The steep hill of this place.
func _hill(s: float) -> float:
	var spot := spot_at(s)
	return STEEP.high(s - float(spot.from), float(spot.to) - float(spot.from)) if spot and spot.kind == "steep" else 0.0


## How far the usual ice sinks away under the ice of a great moment.
func _low(s: float) -> float:
	var spot := spot_at(s)
	if spot.is_empty() or spot.kind == "steep":
		return 0.0
	return 1.3 * smoothstep(0.0, 3.5, s - float(spot.from)) * smoothstep(0.0, 3.5, float(spot.to) - s) + (ABYSS.deep(s - float(spot.from)) if spot.kind == "abyss" else 0.0)


## Would something of the climate stand in a great moment?
func _in_the_way(at: Vector3) -> bool:
	for one in moments:
		if -at.z > one.from - 1.5 and -at.z < one.to + 1.0 and one.clear_of(-at.z, at.x - one.middle):
			return true
	return false


## Builds the next one before anything is planted there, and takes the last one away.
func _raise(s: float) -> void:
	if spots.is_empty():
		return
	for place_: float in [s, s + AHEAD + 60.0]:
		_raise_one(s, spot_at(place_))
	for one in moments:
		if s > one.from - 95.0 and s < one.from:
			ready_fast(one)
	while not moments.is_empty() and moments[0].to < s - BEHIND:
		for part in moments[0].parts() + (moments[0].twin.parts() if moments[0].twin else [] as Array[SlideMoment]):
			for prize in part.prizes + part.fast_prizes:
				if is_instance_valid(prize.node):
					(prize.node as Node).queue_free()
		moments.pop_front()


func _raise_one(s: float, spot: Dictionary) -> void:
	if spot and spot.from < s + AHEAD + 60.0 and spot.to > s and not moments.any(func(one: SlideMoment) -> bool: return one.from == spot.from):
		var one := SlideMoment.make(spot.kind, self, spot.from, spot.to, spot.side)
		moments.append(one)
		var theme := theme_at(one.from)
		if not one.ground:
			for part in one.parts():
				for piece in part.pieces():
					grow(func(box: Array) -> void: part.build(box, piece.x, piece.y), one.from, one.to + 4.0, _look)
			for work in one.others():
				grow(work, one.from, one.to + 4.0, _look)
		var things := one.props()
		for thing in things:
			var all: Array[Transform3D] = []
			all.assign(things[thing])
			var what := theme.moment_thing(thing)
			if what.is_empty() or all.is_empty():
				continue
			if what[1] != 1.0:
				all.assign(all.map(func(at: Transform3D) -> Transform3D: return at * Transform3D(Basis.from_scale(Vector3.ONE * float(what[1])), Vector3.ZERO)))
			plant(what[0], all, one.to + 4.0, true)
		one.furnish(theme)
		for part in one.parts():
			for coin in part.coins():
				_prize(part, coin[0], coin[1], coin[2], coin[3])


## What only a turbo run needs: more coins and the light, both hidden. Later than the rest, so that not everything comes in the same frame.
func ready_fast(one: SlideMoment) -> void:
	if not bob or one.glow_look or not one.wild():
		return
	one.glow_look = ShaderMaterial.new()
	if one.has_twin():
		one.twin = SlideMoment.make(one.kind, self, one.from, one.to, one.side, true)
	for part in (one.twin if one.twin else one).parts():
		part.turbo = true
		for coin in part.coins():
			_prize(part, coin[0], coin[1], coin[2], coin[3], true)
		part.glow_look = ShaderMaterial.new()
		part.glow_look.shader = load("res://assets/shaders/slide_light.gdshader")
		part.glow_look.set_shader_parameter("tail", part.tail())
		for piece in part.lights():
			var look := part.glow_look
			if piece[4]:  # it runs ahead
				look = part.glow_look.duplicate()
				look.set_shader_parameter("road", 1.0)
				part.road_look = look
			var node := grow(func(box: Array) -> void: part.light(box, piece[0], piece[1], piece[2], piece[3]), one.from + 80.0, one.to + 40.0, look)
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			node.hide()
			part.glows.append(node)
		part.turbo = part == one.twin


func _prize(one: SlideMoment, q: float, u: float, h: float, worth: int, fast := false) -> void:
	var at := one.on(q, u, h + 0.55)
	var node := MeshInstance3D.new()
	node.mesh = theme_at(one.from).mesh("Coin" if worth > 0 else "Heart")
	var size := 2.1 if worth > 1 else 1.3
	node.transform = Transform3D(at.basis.scaled_local(Vector3.ONE * size), at.origin)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_range_end = 75.0
	add_child(node)
	if fast:  # no shadow: most of them hang in the air, and nobody sees it so fast
		node.hide()
	else:
		var spot := MeshInstance3D.new()
		spot.mesh = _spot
		spot.position.y = (-0.51 - h) / size
		spot.visibility_range_end = 40.0
		node.add_child(spot)
	(one.fast_prizes if fast else one.prizes).append({"kind": "coin" if worth > 0 else "heart", "q": q, "s": one.s_at(q), "u": u, "h": h, "worth": worth, "node": node, "base": node.basis})


# --- trees, fences, icebergs, audience ---

## The audience with a fence in front of it, now on the left, now on the right, up to a place.
func fences(theme: SlideTheme, to: float) -> void:
	var posts: Array[Transform3D] = []
	var ropes: Array[Transform3D] = []
	_fence_at = maxf(_fence_at, _planted)  # the climate before may have had no fences
	while _fence_at < to:
		_fence(posts, ropes, _fence_at, _fence_side)
		for i in random.randi_range(2, 3):
			seats.append({"s": _fence_at + 2.0 + i * 1.9 + random.randf_range(0, 0.5), "u": _fence_side * (half_at(_fence_at) + random.randf_range(1.9, 3.0))})
		_fence_side = -_fence_side
		_fence_at += random.randf_range(17.0, 23.0)
	plant(theme.mesh("Post"), posts, to + 8.0)
	plant(theme.mesh("Rope"), ropes, to + 8.0)


## Boards with arrows on the high side of the turns.
func _signs(from: float, to: float) -> void:
	var boards: Dictionary[String, Array] = {"TurnLeft": [], "TurnRight": []}
	var s := ceilf(from / 7.0) * 7.0
	while s < to:
		var turn := lean(s)
		var crowded := seats.any(func(seat: Dictionary) -> bool: return float(seat.u) * turn > 0.0 and s > float(seat.s) - 3.5 and s < float(seat.s) + 9.0)
		if absf(turn) > 0.85 and border(s) - s > 12.0 and not crowded:
			var u := signf(turn) * (half + 1.15)
			var at := place(s, u)
			at.y = snow_level(s, u) - 0.1
			boards["TurnLeft" if turn > 0.0 else "TurnRight"].append(Transform3D(Basis(Vector3.UP, -heading(s) - signf(turn) * 0.35), at))
		s += 7.0
	for which in boards:
		var all: Array[Transform3D] = []
		all.assign(boards[which])
		plant(model(which), all, to + 8.0)


## A place on the snow beside the track, turned somehow.
func beside(s: float, u: float, size := 1.0, turn := INF) -> Transform3D:
	var at := place(s, u)
	at.y = snow_level(s, u) - 0.15 * size
	return Transform3D(Basis(Vector3.UP, random.randf() * TAU if turn == INF else turn - heading(s)).scaled(Vector3.ONE * size), at)


## A gate across the track.
func arch(theme: SlideTheme, s: float) -> void:
	var wide := 1.22 * half_at(s) / HALF
	var all: Array[Transform3D] = [Transform3D(Basis(Vector3.UP, -heading(s)) * Basis.from_scale(Vector3(wide, 1.30, 1.22)), place(s, 0.0, -0.1))]
	plant(theme.mesh("Arch"), all, s + 8.0)


## Height of the snow beside the track.
func snow_level(s: float, u: float) -> float:
	var row := _section(s)
	for i in row.size() - 1:
		if u >= float(row[i][0]) and u <= float(row[i + 1][0]):
			var high := lerpf(row[i][1], row[i + 1][1], inverse_lerp(row[i][0], row[i + 1][0], u))
			return _rise(s) + high - _sinks(s, u)
	return 0.0


func _fence(posts: Array[Transform3D], ropes: Array[Transform3D], from: float, side: float) -> void:
	var before := Vector3.INF
	for i in 5:
		var s := from + i * 2.4
		var u := side * (half_at(s) + 1.15)
		var at := place(s, u)
		at.y = snow_level(s, u)
		posts.append(Transform3D(Basis(Vector3.UP, i * 1.3), at))
		if before != Vector3.INF:
			var way := at - before
			var turn := Basis.looking_at(way)
			ropes.append(Transform3D(Basis(turn.x, turn.y, turn.z * way.length()), before))
		before = at


## Audience place in the world.
func seat(which: Dictionary) -> Vector3:
	var at := place(which.s, which.u)
	at.y = snow_level(which.s, which.u) if absf(which.u) > half_at(which.s) + 0.3 else at.y
	return at


## Many copies of one thing, drawn at once.
func plant(what: Mesh, all: Array[Transform3D], to: float, anywhere := false) -> MultiMeshInstance3D:
	if all.is_empty():
		return null
	if not anywhere and not moments.is_empty():  # maybe nothing is left, but the caller still gets a node
		all = all.filter(func(at: Transform3D) -> bool: return not _in_the_way(at.origin))
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = what
	many.instance_count = all.size()
	for i in all.size():
		many.set_instance_transform(i, all[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	keep(node, to)
	return node
