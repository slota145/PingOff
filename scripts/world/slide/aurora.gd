extends SlideWoods
## A village of igloos at night, with warm lanterns, under a waving aurora (docs/references/race_tracks.jpg, the last picture).
## The village is planned in cells of 27 m only from s and the shape of the track, because glow() is asked on other threads where the lamps are.

const CELL := 27.0
## Lamps in a cell, all on one side.
const LAMPS: Array[float] = [3.0, 11.5, 20.0]
const LAMP_OUT := 1.55
const HOUSE_OUT := 6.9
const WARM := Color(1.0, 0.60, 0.10)
const COLD := Color(0.16, 0.62, 0.86)
const WONDERS: Array[String] = ["fire", "tree", "lanterns", "statue"]

var _halo: QuadMesh
var _curtains: Array[ShaderMaterial] = []
var _star_look: ShaderMaterial


func _init() -> void:
	ball = "BallAurora"
	trim = Color("#a06bff")
	moods = [[Color(0.075, 0.055, 0.27), Color(0.25, 0.29, 0.62), Color(0.76, 0.82, 1.00), 0.44, Color(0.46, 0.60, 0.98)]]
	snow = Color("#eef2ff")
	ground = Color("#e6ecff")
	bed = Color("#8ed2f6")
	wall = Color("#5c8fe0")
	sea = [Color(0.07, 0.10, 0.32), Color(0.16, 0.24, 0.55), Color(0.55, 0.75, 0.98)]
	crumbs = Color("#e8f0ff")


func dress_up() -> void:
	SlidePaint.dress(_models, ["FanA", "FanB", "Skylantern"], [], ["Range"])
	_halo = SlidePaint.halo(3.4, PackedColorArray([Color(1, 0.75, 0.36, 0.62), Color(1, 0.62, 0.25, 0.20), Color(1, 0.55, 0.2, 0.0)]), PackedFloat32Array([0.0, 0.42, 1.0]))


# --- the plan of the village ---

## A chance that is always the same for a cell of this track.
static func _dice(track: SlideTrack, cell: int, what: int) -> float:
	return fposmod(sin(cell * 12.9898 + what * 78.233 + track._phase.x * 37.7) * 4375.85, 1.0)


## The side of the lamps in a cell; the audience is on the other one.
static func _lamp_side(track: SlideTrack, cell: int) -> float:
	return -1.0 if _dice(track, cell, 1) < 0.5 else 1.0


## Not in the gates, where two climates meet.
static func _open(track: SlideTrack, s: float) -> bool:
	var end := track.border(s)
	return end - s > 8.0 and (s > end - SlideTrack.LEVEL + 8.0 or SlideTrack.level(s) == 0)


## In every third cell there is a wonder in place of the audience.
static func _wonder(cell: int) -> String:
	return WONDERS[posmod(cell / 3, WONDERS.size())] if posmod(cell, 3) == 1 else ""


static func _house_a(track: SlideTrack, cell: int) -> bool:
	return _dice(track, cell, 2) < 0.78


static func _house_b(track: SlideTrack, cell: int) -> bool:
	return _wonder(cell) == "" and _dice(track, cell, 3) < 0.55


func glow(track: SlideTrack, s: float, u: float) -> Color:
	var warm := 0.0
	var cold := 0.0
	var here := floori(s / CELL)
	var half := track.half_at(s)
	for cell in range(here - 1, here + 2):
		var side := _lamp_side(track, cell)
		var begin := cell * CELL
		for lamp in LAMPS:
			if absf(s - begin - lamp) < 6.5 and _open(track, begin + lamp):
				warm += 0.55 * _spot(s - begin - lamp, u - side * (half + 0.7), 2.9)
		if absf(s - begin - 5.0) < 9.0 and _house_a(track, cell) and _open(track, begin + 7.5):
			warm += 0.85 * _spot(s - begin - 4.3, u - side * (half + HOUSE_OUT - 2.2), 2.3)
		if absf(s - begin - 19.0) < 9.0 and _house_b(track, cell) and _open(track, begin + 21.5):
			warm += 0.85 * _spot(s - begin - 18.3, u + side * (half + HOUSE_OUT - 2.2), 2.3)
		var what := _wonder(cell)
		if what != "" and absf(s - begin - 14.0) < 11.0 and _open(track, begin + 14.0):
			match what:
				"fire":
					warm += 1.0 * _spot(s - begin - 14.0, u + side * (half + 5.0), 4.2)
				"tree":
					warm += 0.62 * _spot(s - begin - 14.0, u + side * (half + 6.0), 4.8)
				"statue":
					cold += 1.0 * _spot(s - begin - 14.0, u + side * (half + 5.0), 4.4)
	return WARM * minf(warm, 1.0) + COLD * minf(cold, 1.0)


static func _spot(along: float, across: float, wide: float) -> float:
	return exp(-(along * along + across * across) / (wide * wide))


# --- building it ---

func scenery(track: SlideTrack, from: float, to: float) -> void:
	_forget(from)
	var lamps: Array[Transform3D] = []
	var halos: Array[Transform3D] = []
	var strings: Array[Transform3D] = []
	var houses: Array[Transform3D] = []
	var posts: Array[Transform3D] = []
	var ropes: Array[Transform3D] = []
	var crowds: Array[Array] = [[], []]
	for cell in range(floori(from / CELL), floori(to / CELL) + 1):
		var side := _lamp_side(track, cell)
		var begin := cell * CELL
		var before := Vector3.INF
		for lamp in LAMPS:
			var s := begin + lamp
			if not _open(track, s) or s < -12.0:
				before = Vector3.INF
				continue
			# the string of bulbs may begin in the piece before
			var u := side * (track.half_at(s) + LAMP_OUT)
			var stand := track.beside(s, u, 1.0, PI if side > 0.0 else 0.0)
			var top := stand * Vector3(0, 3.35, 0)
			if s >= from and s < to:
				lamps.append(stand)
				halos.append(Transform3D(Basis.IDENTITY, stand * Vector3(0.85, 2.42, 0)))
				_taken.append(Vector3(s, u, 0.9))
				if before != Vector3.INF:
					strings.append(SlidePaint.line(before, top))
			before = top
		if _house_a(track, cell):
			_house(track, houses, crowds, begin + 7.5, side, from, to)
		if _house_b(track, cell):
			_house(track, houses, crowds, begin + 21.5, -side, from, to)
		var middle := begin + 14.0
		if middle >= from and middle < to and _open(track, middle) and _wonder(cell) != "":
			_build_wonder(track, _wonder(cell), middle, -side, crowds)
		elif _wonder(cell) == "" and begin + 6.0 >= from and begin + 6.0 < to and _open(track, begin + 6.0) and _open(track, begin + 17.0) and begin > 0.0:
			_friends(track, posts, ropes, crowds, begin + 6.0, -side)
	track.plant(mesh("Lamp"), lamps, to + 10.0)
	var bulbs := track.plant(mesh("Bulbs"), strings, to + 10.0)
	_near(bulbs, 130.0)
	_airy(bulbs)
	var lights := track.plant(_halo, halos, to + 8.0)
	_near(lights, 115.0)
	_airy(lights)
	track.plant(mesh("Igloo"), houses, to + 8.0)
	track.plant(mesh("Post"), posts, to + 14.0)
	_airy(track.plant(mesh("Rope"), ropes, to + 14.0))
	for i in 2:
		var all: Array[Transform3D] = []
		all.assign(crowds[i])
		_near(track.plant(mesh(["FanA", "FanB"][i]), all, to + 14.0), 95.0)
	_woods(track, from, to)
	_hills(track, from, to)


## An igloo whose door looks at the way and at the coming penguin; somebody may stand in front of it.
func _house(track: SlideTrack, houses: Array[Transform3D], crowds: Array[Array], s: float, side: float, from: float, to: float) -> void:
	if s < from or s >= to or not _open(track, s):
		return
	var u := side * (track.half_at(s) + HOUSE_OUT)
	houses.append(track.beside(s, u, track.random.randf_range(0.88, 1.08), -side * 0.65))
	_taken.append(Vector3(s, u, 3.0))
	_taken.append(Vector3(s - 3.4, u - side * 2.2, 1.6))
	if track.random.randf() < 0.6:
		crowds[track.random.randi_range(0, 1)].append(track.beside(s - 3.9, u - side * 1.0, 1.0, -side * 0.9))


## The fence, places for the friends of the player, and a few guests behind.
func _friends(track: SlideTrack, posts: Array[Transform3D], ropes: Array[Transform3D], crowds: Array[Array], s: float, side: float) -> void:
	track._fence(posts, ropes, s, side)
	for i in track.random.randi_range(2, 3):
		track.seats.append({"s": s + 2.0 + i * 1.9 + track.random.randf_range(0, 0.5), "u": side * (track.half_at(s) + track.random.randf_range(1.9, 3.0))})
	for i in track.random.randi_range(2, 4):
		var at := s + track.random.randf_range(0.0, 9.0)
		var u := side * (track.half_at(at) + track.random.randf_range(3.7, 5.0))
		if _free(at, u, 0.55):
			_taken.append(Vector3(at, u, 0.55))
			crowds[track.random.randi_range(0, 1)].append(track.beside(at, u, track.random.randf_range(0.85, 1.2), -side * track.random.randf_range(0.5, 1.1)))


func _build_wonder(track: SlideTrack, what: String, s: float, side: float, crowds: Array[Array]) -> void:
	match what:
		"fire":
			var u := side * (track.half_at(s) + 5.0)
			_taken.append(Vector3(s, u, 3.4))
			var place := track.beside(s, u, 1.0, -side * 0.35)
			_one(track, "Fire", place, s + 8.0)
			var flames := _one(track, "Flames", place, s + 8.0)
			_airy(flames)
			var flicker := flames.create_tween().set_loops()
			for size: Vector3 in [Vector3(0.92, 1.15, 0.92), Vector3(1.08, 0.90, 1.08), Vector3(0.96, 1.06, 0.96), Vector3(1.04, 0.94, 1.04)]:
				flicker.tween_property(flames, "scale", size, 0.16)
			for spot: Vector3 in [Vector3(-1.85, 0.15, -0.5), Vector3(1.85, 0.15, -0.5), Vector3(-1.25, 0.05, -1.7), Vector3(1.2, 0.05, -1.75)]:
				var on := place * spot
				var look := (place.origin - on) * Vector3(1, 0, 1)
				crowds[track.random.randi_range(0, 1)].append(Transform3D(Basis(Vector3.UP, atan2(look.x, look.z)), on))
			var light := _one(track, "", place.translated_local(Vector3(0, 0.6, 0)), s + 8.0)
			light.mesh = _halo
			light.scale = Vector3.ONE * 1.7
			_airy(light)
		"tree":
			var u := side * (track.half_at(s) + 6.6)
			_taken.append(Vector3(s, u, 3.2))
			_one(track, "Tree", track.beside(s, u, 1.1, 0.0), s + 8.0)
			for i in 5:
				var at := s - 2.6 + i * 1.3
				var there := side * (track.half_at(at) + 2.9 + 0.5 * absf(i - 2.0) * 0.5)
				crowds[i % 2].append(track.beside(at, there, 1.0, -side * 0.9))
		"statue":
			var u := side * (track.half_at(s) + 5.2)
			_taken.append(Vector3(s, u, 2.6))
			_one(track, "Statue", track.beside(s, u, 1.15, -side * 0.5), s + 8.0)
		"lanterns":
			# a flock of paper lanterns over the snow and the way, higher than any jump
			var all: Array[Transform3D] = []
			for i in 16:
				var at := s + track.random.randf_range(-9.0, 12.0)
				var u := side * track.random.randf_range(-3.0, 12.0)
				var high := track.random.randf_range(5.6, 10.5)
				all.append(Transform3D(Basis(Vector3.UP, track.random.randf() * TAU).scaled(Vector3.ONE * track.random.randf_range(0.9, 1.5)), track.place(at, 0.0) + Vector3(u, high, 0)))
			_airy(track.plant(mesh("Skylantern"), all, s + 16.0))
			for i in 4:
				var at := s - 3.0 + i * 1.7
				crowds[i % 2].append(track.beside(at, side * (track.half_at(at) + 2.4 + (i % 2) * 0.9), 1.1, -side * 0.7))


func _one(track: SlideTrack, thing: String, where: Transform3D, to: float) -> MeshInstance3D:
	if thing != "":
		return super(track, thing, where, to)
	var node := MeshInstance3D.new()
	node.transform = where
	track.keep(node, to)
	return node


# --- the sky ---

func around() -> Node3D:
	if not has("Range"):
		return null
	var node := Node3D.new()
	_star_look = ShaderMaterial.new()
	_star_look.shader = load("res://assets/shaders/slide_stars.gdshader")
	var stars := SlidePaint.far(_stars(_star_look))
	stars.name = "Stars"
	node.add_child(stars)
	_curtains.clear()
	# from, to (degrees), folds, how deep, foot (metres), height, colours
	for band: Array in [[-100.0, -8.0, 1.6, 12.0, 34.0, 62.0, Color(0.22, 1.0, 0.50), Color(0.70, 0.30, 1.0)],
			[-30.0, 34.0, 1.35, 13.0, 30.0, 70.0, Color(0.28, 1.0, 0.55), Color(1.0, 0.30, 0.78)],
			[14.0, 104.0, 1.7, 12.0, 33.0, 64.0, Color(0.20, 1.0, 0.62), Color(0.90, 0.32, 0.95)]]:
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/slide_aurora.gdshader")
		look.set_shader_parameter("own", _curtains.size() * 2.3)
		look.set_shader_parameter("low", band[6])
		look.set_shader_parameter("high", band[7])
		_curtains.append(look)
		node.add_child(SlidePaint.far(_curtain(band, look)))
	var peaks := SlidePaint.far(mesh("Range"))
	peaks.name = "Range"
	node.add_child(peaks)
	var falling := SlidePaint.far(_streak(_star_look))
	falling.name = "Falling"
	node.add_child(falling)
	return node


static func _curtain(band: Array, look: Material) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	const LONG := 72
	const HIGH := 4
	for i in LONG + 1:
		var t := float(i) / LONG
		var bend := sin(t * TAU * float(band[2]))
		var a := deg_to_rad(lerpf(band[0], band[1], t) + float(band[3]) * bend)
		var far := 222.0 + 14.0 * cos(t * TAU * float(band[2]))
		# how fast it goes to the side here: slow where it turns back
		var turning := absf((float(band[1]) - float(band[0])) / (TAU * float(band[2]) * float(band[3])) + cos(t * TAU * float(band[2])))
		for j in HIGH + 1:
			var v := float(j) / HIGH
			tool.set_color(Color(1, 1, 1, 0.12 + 0.88 * smoothstep(0.0, 0.5, turning)))
			tool.set_uv(Vector2(t, v))
			tool.add_vertex(Vector3(far * sin(a), float(band[4]) - 17.0 * sin(t * 6.4 + 0.5 + float(band[2])) * (0.4 + 0.6 * t) + float(band[5]) * (0.75 + 0.25 * cos(t * 9.0)) * v, -far * cos(a)))
	for i in LONG:
		for j in HIGH:
			var p := i * (HIGH + 1) + j
			for k: int in [p, p + 1, p + HIGH + 1, p + 1, p + HIGH + 2, p + HIGH + 1]:
				tool.add_index(k)
	tool.set_material(look)
	return tool.commit()


static func _stars(look: Material) -> ArrayMesh:
	var dice := RandomNumberGenerator.new()
	dice.seed = 12
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 260:
		var a := deg_to_rad(dice.randf_range(-105.0, 105.0))
		var e := deg_to_rad(dice.randf_range(4.0, 34.0))
		var out := Vector3(cos(e) * sin(a), sin(e), -cos(e) * cos(a))
		var right := out.cross(Vector3.UP).normalized()
		var up := right.cross(out)
		var great := i % 9 == 0
		var size := dice.randf_range(1.8, 3.0) if great else dice.randf_range(0.35, 0.8)
		tool.set_color(Color(1.0, 0.95, 0.8) if i % 4 == 0 else Color(0.85, 0.92, 1.0))
		tool.set_uv(Vector2(dice.randf(), 0))
		for turn in (2 if great else 1):
			# a great star is a cross of two thin diamonds
			var x := right * size * (0.13 if great and turn == 0 else 1.0)
			var y := up * size * (0.13 if great and turn == 1 else 1.0)
			for corner: Vector3 in [x, y, -x, x, -x, -y]:
				tool.add_vertex(out * 242.0 + corner)
	tool.set_material(look)
	return tool.commit()


## A falling star: a thin bright tail.
static func _streak(look: Material) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for corner: Array in [[Vector3(0, -0.6, 0), 1.0], [Vector3(0, 0.6, 0), 1.0], [Vector3(-26, 0, 0), 0.0]]:
		tool.set_color(Color(1, 1, 0.9) * float(corner[1]))
		tool.add_vertex(corner[0])
	tool.set_material(look)
	return tool.commit()


func breathe(node: Node3D, part: float, time: float) -> void:
	var peaks := node.get_node("Range") as MeshInstance3D
	SlidePaint.tune(node, peaks.mesh.surface_get_material(0) as ShaderMaterial)
	var here := smoothstep(0.0, 1.0, part)
	peaks.position.y = -36.0 * (1.0 - here)
	for look in _curtains:
		look.set_shader_parameter("strength", here * 0.95)
	_star_look.set_shader_parameter("strength", here)
	# a falling star every eleven seconds
	var falling := node.get_node("Falling") as Node3D
	var t := fmod(time, 11.0)
	falling.visible = t < 1.1
	var way := -1.0 if fmod(time, 22.0) < 11.0 else 1.0
	falling.position = Vector3(way * (70.0 - 95.0 * t), 74.0 - 26.0 * t, -205.0)
	falling.rotation.z = -0.27 if way < 0.0 else PI + 0.27
