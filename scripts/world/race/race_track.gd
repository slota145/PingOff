class_name RaceTrack
extends SlideTrack
## The track of the belly race: wider ice, one climate from the start to the finish, places where the way splits in two. Everything that
## lies on the way is planned at once (things), because the six penguins are far apart; race.gd shows what is near.

const WIDE := 4.6
const GRID := 7.0
const LINE := 11.0
const FIRST := 62.0
const FINISH := 960.0
## The snow island of a split: how long, half of its width, and how much wider the ice gets.
const ISLAND := 52.0
const ISLAND_HALF := 1.7
const WIDER := 2.3
## One pattern of things every so many metres.
const STEP := 26.0

## {kind, s, u, h, back}: coin, great, gift, snowman (with skate, phase), boost, ramp, taken from the ice until the time "back" (0 = it is there).
var things: Array[Dictionary] = []
## Where each split begins.
var islands: Array[float] = []
var _all_ramps: Array[Dictionary] = []


func _init() -> void:
	half = WIDE
	bob = false


func set_theme(theme: SlideTheme) -> void:
	themes = [theme]


func build(track_seed: int) -> void:
	random.seed = track_seed
	_plan()
	super.build(random.randi())


func theme_at(_s: float) -> SlideTheme:
	return themes[0]


func border(_s: float) -> float:
	return INF


func _tint(_s: float, what: StringName) -> Color:
	return themes[0].get(what)


## The endless slide puts its things here; the race has a plan already.
func _section_plan(_s: float) -> void:
	pass


# --- the shape ---

## 0 outside, up to 1 in the middle part of a split.
func _split(s: float) -> float:
	for from in islands:
		if s > from - 12.0 and s < from + ISLAND + 12.0:
			return smoothstep(from - 12.0, from + 6.0, s) * (1.0 - smoothstep(from + ISLAND - 6.0, from + ISLAND + 12.0, s))
	return 0.0


func half_at(s: float) -> float:
	return half + WIDER * _split(s)


## Half of the width of the snow island in the middle; 0 = there is none here.
func island(s: float) -> float:
	for from in islands:
		if s > from and s < from + ISLAND:
			return ISLAND_HALF * sqrt(maxf(0.0, sin(PI * pow((s - from) / ISLAND, 0.8))))
	return 0.0


func ramp_height(s: float, u: float) -> float:
	for ramp in _all_ramps:
		var t: float = (s - float(ramp.s)) / RAMP_LONG
		if t >= 0.0 and t <= 1.0:
			var side := absf(u - float(ramp.u))
			if side < RAMP_HALF + 0.35:
				return RAMP_HIGH * pow(t, 1.5) * (1.0 - smoothstep(RAMP_HALF, RAMP_HALF + 0.35, side))
	return 0.0


# --- the plan ---

func _lay_out(kind: String, s: float, u: float, h := 0.0, skate_ := 0.0) -> void:
	var thing := {"kind": kind, "s": s, "u": u, "h": h, "back": 0.0}
	if skate_ > 0.0:
		thing["skate"] = skate_
		thing["phase"] = random.randf() * TAU
	things.append(thing)


func _plan() -> void:
	var slots := int((FINISH - 40.0 - FIRST) / STEP)
	# presents come regularly, splits in the second and the last third, everything else from a shuffled bag
	var splits := [random.randi_range(8, 10), random.randi_range(20, 22)]
	var bag: Array[String] = []
	var slot := 0
	while slot < slots:
		var s := FIRST + slot * STEP
		if slot in splits:
			_island(s)
			slot += 3
			continue
		if slot % 5 == 0:
			for i in 4:
				_lay_out("gift", s + 6.0, -3.3 + i * 2.2)
			_row_of_coins(s + 12.0, random.randf_range(-2.5, 2.5), 3)
		else:
			if bag.is_empty():
				bag = ["wave", "men", "ramps", "boosts", "skaters", "gate", "ramp", "boost_men"]
				for k in range(bag.size() - 1, 0, -1):
					var other := random.randi_range(0, k)
					var kept := bag[k]
					bag[k] = bag[other]
					bag[other] = kept
			_pattern(bag.pop_back(), s)
		slot += 1
	things.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.s < b.s)


func _row_of_coins(s: float, u: float, count: int, bend := 0.0) -> void:
	for k in count:
		_lay_out("coin", s + k * 2.2, clampf(u + bend * k, -WIDE + 0.7, WIDE - 0.7))


func _pattern(what: String, s: float) -> void:
	var side := -1.0 if random.randf() < 0.5 else 1.0
	match what:
		"wave":
			for k in 6:
				_lay_out("coin", s + 3.0 + k * 3.2, side * 3.2 * sin(k * 1.05))
		"men":  # three of five lanes are free
			_lay_out("snowman", s + 9.0, side * 1.0)
			_lay_out("snowman", s + 9.0, side * 3.4)
			_row_of_coins(s + 5.0, -side * 2.2, 3)
			_row_of_coins(s + 7.0, side * 2.2, 1)
		"ramps":
			for way: float in [-1.0, 1.0]:
				_jump(s + 2.0, way * 2.4)
		"ramp":
			_jump(s + 2.0, side * 2.0)
			_lay_out("snowman", s + 7.0, -side * 1.6)
		"boosts":
			_lay_out("boost", s + 4.0, side * 3.0)
			_lay_out("boost", s + 14.0, -side * 1.6)
			_row_of_coins(s + 7.0, side * 3.0, 3, -side * 0.7)
		"boost_men":
			_lay_out("snowman", s + 4.0, -side * 2.6)
			_lay_out("boost", s + 6.0, side * 1.6)
			_lay_out("snowman", s + 15.0, side * 3.4)
			_row_of_coins(s + 12.0, side * 0.4, 2)
		"skaters":
			_lay_out("snowman", s + 7.0, 0.0, 0.0, 2.6)
			_lay_out("snowman", s + 18.0, 0.0, 0.0, 3.0)
			_row_of_coins(s + 9.0, side * 1.5, 3)
		"gate":
			_lay_out("snowman", s + 9.0, -3.2)
			_lay_out("snowman", s + 9.0, 0.0)
			_lay_out("snowman", s + 9.0, 3.2)
			for way: float in [-1.0, 1.0]:
				_row_of_coins(s + 5.5, way * 1.6, 2)


func _jump(s: float, u: float) -> void:
	_all_ramps.append({"s": s, "u": u})
	_lay_out("ramp", s, u)
	for k in 3:
		var t := 0.2 + k * 0.24
		_lay_out("coin", s + RAMP_LONG + 15.0 * t, u, RAMP_HIGH + LAUNCH * t - GRAVITY / 2.0 * t * t)


## The way splits: one side is fast, the other one rich.
func _island(s: float) -> void:
	islands.append(s + 6.0)
	var side := -1.0 if random.randf() < 0.5 else 1.0
	var middle := 4.4
	_lay_out("boost", s + 16.0, side * middle)
	_lay_out("snowman", s + 27.0, side * (middle - 1.3))
	_lay_out("boost", s + 38.0, side * (middle + 0.6))
	_lay_out("gift", s + 18.0, -side * (middle - 0.8))
	_lay_out("gift", s + 18.0, -side * (middle + 1.0))
	for k in 6:
		_lay_out("great" if k == 5 else "coin", s + 24.0 + k * 2.8, -side * (middle + 0.9 * sin(k * 0.9)))


# --- the island as a model ---

## Lofted along the way, so that it bends with it: soft snow on top, blue ice below.
func island_mesh(from: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var snow := themes[0].snow
	var wall := themes[0].wall
	var rows := int(ISLAND / 1.3)
	var width := 11
	for j in rows + 1:
		var s := from + ISLAND * j / rows
		var w := maxf(island(s), 0.02)
		var high := 0.95 * minf(1.0, w / 0.7)
		var profile: Array[Array] = [[-1.0, -0.05, wall], [-1.02, 0.55, wall], [-1.08, 0.66, snow], [-0.95, 0.9, snow], [-0.5, 1.12, snow], [0.0, 1.2, snow]]
		for i in width:
			var p: Array = profile[i] if i < 6 else profile[10 - i]
			var u := float(p[0]) * w * (1.0 if i < 6 else -1.0) + 0.05 * sin(s * 1.7 + i)
			tool.set_color(Color((p[2] as Color).r, (p[2] as Color).g, (p[2] as Color).b, 0.4 if p[2] == wall else 0.0))
			tool.set_uv(Vector2(u, s))
			tool.add_vertex(place(s, u, float(p[1]) * high * (1.0 + 0.12 * sin(s * 0.5))))
	for j in rows:
		for i in width - 1:
			var p := j * width + i
			for k: int in [p, p + width, p + 1, p + 1, p + width, p + width + 1]:
				tool.add_index(k)
	tool.generate_normals()
	var mesh := tool.commit()
	mesh.surface_set_material(0, _look)
	return mesh
