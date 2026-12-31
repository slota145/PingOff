extends SlideTheme
## A cave of ice with glowing crystals (docs/references/race_tracks.jpg, in the middle). The way goes in through a hill of rock and snow
## and out into the light. The walls are counted along the track (_shell): ribs, side caves and halls with a hole in the ceiling.

## Metres between two rings of points of the walls, and pieces of a ring.
const RING := 1.5
const PARTS := 22
## Halls with a hole in the ceiling, side caves and ribs come again and again, but never exactly.
const HALL := 84.0
const NICHE := 42.0
const RIB := 15.0
## Metres between two surprises.
const FUN := 62.0
const DARK := Color("#24468f")
const MIDDLE := Color("#3f9fce")
const LIGHT := Color("#8fe6ee")
const PURPLE := Color("#8a63e6")
const PINK := Color("#d9a6ff")
const DAY := Color("#e6ffff")

var _wall_look: ShaderMaterial
var _beam_look: ShaderMaterial
var _pool_look: ShaderMaterial
var _door_look: ShaderMaterial
var _beams: ArrayMesh
var _glow: Array[PlaneMesh] = []
## Where the surprise of this piece stands: {s, u}, like the seats.
var _taken: Array[Dictionary] = []


func _init() -> void:
	moments = ["tunnel", "steep"]  # the ceiling is too low for the giant ball: its camera looks from high above
	trim = Color("#ffb12e")
	snow = Color("#eef3ff")
	ground = Color("#dbe6fd")
	bed = Color("#8fdcee")
	wall = Color("#3fa3cf")
	land = 23.0
	moods = [
		[Color(0.20, 0.42, 0.72), Color(0.40, 0.72, 0.90), Color(0.84, 0.97, 1.00), 0.46, Color(0.60, 0.78, 1.00)],
		[Color(0.34, 0.32, 0.72), Color(0.60, 0.60, 0.94), Color(0.94, 0.92, 1.00), 0.46, Color(0.70, 0.72, 1.00)],
	]
	fog_begin = 22.0
	fog_end = 150.0
	quick = 1.4
	crumbs = Color("#d8f8ff")
	_wall_look = _material("cave_wall")
	_beam_look = _material("cave_light", {"color": Color(0.66, 0.96, 1.0), "strength": 0.55})
	_pool_look = _material("cave_light", {"color": Color(0.80, 1.0, 1.0), "strength": 0.34, "shape": 1})
	_door_look = _material("cave_light", {"color": Color(1.0, 0.97, 0.86), "strength": 0.95, "shape": 2})
	for color: Color in [Color(0.36, 0.90, 1.0), Color(0.76, 0.48, 1.0)]:
		var look := _material("cave_glow", {"color": color, "strength": 0.62})
		var plane := PlaneMesh.new()
		plane.size = Vector2(6.2, 5.2)
		plane.material = look
		_glow.append(plane)


static func _material(file: String, values := {}) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/%s.gdshader" % file)
	for key: String in values:
		look.set_shader_parameter(key, values[key])
	return look


func dress_up() -> void:
	_shine("Crystals", "gem", Color("#2f6be6"), Color("#7df4ff"), 0.0, 1.9)
	_shine("Violet", "violet", Color("#5b3fe0"), Color("#ee9dff"), 0.0, 1.7)
	_shine("Icicles", "gem", Color("#f2ffff"), Color("#5cb9de"), -0.9, 0.1, 0.03)
	_shine("Shard", "deep", Color("#2a64b4"), Color("#7fdcea"), 0.0, 3.4, 0.03)
	for thing: String in ["Front", "Cart", "Ramp"]:
		_shine(thing, "gem", Color("#5fb6ee"), Color("#b4fcff"), 0.0, 3.0)
		_shine(thing, "violet", Color("#7d5cf0"), Color("#f0b8ff"), 0.0, 3.0)
	for thing: String in ["Snowman", "Post", "Cart", "Narwhal"]:
		_shine(thing, "lamp", Color("#ffc84f"), Color("#fff0a8"), 0.0, 1.5)
	for thing: String in ["Front"]:
		_light(thing, "ice", 0.22)
		_light(thing, "deep", 0.22)
	_light("Bat", "fur", 0.25)


func _find(thing: String, look: String) -> int:
	var what := _models[thing]
	for i in what.get_surface_count():
		if what.surface_get_material(i) and what.surface_get_material(i).resource_name == look:
			return i
	return -1


func _shine(thing: String, look: String, low: Color, high: Color, from: float, to: float, breath := 0.08) -> void:
	var i := _find(thing, look)
	if i >= 0:
		_models[thing].surface_set_material(i, _material("cave_crystal", {"low": low, "high": high, "from": from, "to": to, "breath": breath}))


func _light(thing: String, look: String, power: float) -> void:
	var i := _find(thing, look)
	if i >= 0:
		var own := _models[thing].surface_get_material(i) as StandardMaterial3D
		own.emission_enabled = true
		own.emission = own.albedo_color * power


# --- the shape of the cave: only numbers, read by other threads too ---

## The same chance for the same numbers, 0..1.
static func _lot(a: int, b: int) -> float:
	return fposmod(sin(a * 12.9898 + b * 78.233) * 43758.5453, 1.0)


## 1 deep in the cave, 0 at the ways in and out: there the opening has to fit.
static func _inside(track: SlideTrack, s: float) -> float:
	var end := track.border(s)
	var part := 1.0 if track.themes.size() == 1 else smoothstep(6.0, 18.0, end - s)
	return part if SlideTrack.level(s) == 0 or track.themes.size() == 1 else part * smoothstep(6.0, 18.0, s - end + SlideTrack.LEVEL)


static func _hall_at(n: int) -> float:
	return n * HALL + 62.0 + 8.0 * (_lot(n, 3) - 0.5)


static func _niche_at(n: int) -> float:
	return n * NICHE + 4.0 + 8.0 * _lot(n, 5)


static func _niche_side(n: int) -> float:
	return -1.0 if (n + int(_lot(n, 7) * 1.4)) % 2 else 1.0


static func _hall(s: float) -> float:
	var far := (s - _hall_at(int(floorf((s - 20.0) / HALL)))) / 13.0
	return exp(-far * far)


static func _rib(s: float) -> float:
	var n := int(roundf(s / RIB))
	var far := (s - n * RIB - 5.0 * (_lot(n, 11) - 0.5)) / 2.1
	return exp(-far * far) * (0.65 + 0.35 * _lot(n, 12))


## How deep a side cave is here, 0..1.
static func _niche(s: float, side: float) -> float:
	var n := int(floorf(s / NICHE))
	var far := absf(s - _niche_at(n))
	return smoothstep(5.2, 2.6, far) if side == _niche_side(n) else 0.0


## Where the way forks there is a bigger hall on the right, for the gate of the old mine.
static func _fork_room(track: SlideTrack, s: float) -> float:
	var spot := track.spot_at(s)
	if spot.is_empty() or spot.kind != "fork":
		return 0.0
	return smoothstep(spot.from + 2.0, spot.from + 22.0, s) * (1.0 - smoothstep(spot.to - 22.0, spot.to - 6.0, s))


## A point of the wall; turn 0 = its foot on the left, PI = its foot on the right. Gives [the place, how much violet, how much daylight].
## rough: quicker, the foot of the wall is not exactly on the snow.
static func _shell(track: SlideTrack, s: float, turn: float, rough := false) -> Array:
	var deep := _inside(track, s)
	var side := -1.0 if turn < PI / 2 else 1.0
	var across := absf(cos(turn))
	var up := pow(maxf(sin(turn), 0.0), 0.85)
	var hall := _hall(s) * deep
	var rib := _rib(s) * deep
	var half := track.half_at(s)
	var wide := half + 6.6 + 0.8 * sin(s / 11.0 + side * 1.3) + 2.2 * hall - 2.1 * rib
	var room := _fork_room(track, s) if side > 0.0 else 0.0
	wide += 21.0 * room
	var high := 8.2 + 0.7 * (half - SlideTrack.HALF) + 0.6 * sin(s / 9.0) + 2.4 * hall - 1.6 * rib + 2.0 * room
	var hole := _niche(s, side) * deep * smoothstep(0.78, 0.45, up)
	var u := side * (wide * pow(across, 0.6) + 6.4 * hole)
	var day := 0.0
	if hall > 0.3:
		var far := Vector2((s - _hall_at(int(floorf((s - 20.0) / HALL)))) / 3.4, u / 3.4).length()
		day = smoothstep(1.25, 0.45, far) * smoothstep(0.7, 0.9, up)
	var ice := track.place(s, 0.0).y
	var foot := ice if rough else track.snow_level(s, side * clampf(absf(u), half + 2.0, 12.0 if room > 0.0 else 99.0)) - 0.7
	var at := track.place(s, u)
	at.y = lerpf(foot, ice + high, up) + 7.0 * day
	return [at, hole, day]


## Counts the walls from one ring to another, on another thread. Every facet has its own colour, light and edges.
func _walls(box: Array, track: SlideTrack, from: int, to: int, fork: SlideMoment) -> void:
	var places: Array[PackedVector3Array] = []
	var violet: Array[PackedFloat32Array] = []
	var days: Array[PackedFloat32Array] = []
	for k in range(from, to + 1):
		var line := PackedVector3Array()
		var some := PackedFloat32Array()
		var day := PackedFloat32Array()
		for i in PARTS + 1:
			var rough := 0.0 if i == 0 or i == PARTS else 1.0
			var s := k * RING + rough * 0.9 * (_lot(k, i + 40) - 0.5)
			var one := _shell(track, s, clampf(PI * (i + rough * 0.7 * (_lot(k, i + 80) - 0.5)) / PARTS, 0.0, PI))
			var at: Vector3 = one[0]
			var middle := track.place(s, 0.0, 3.0)
			at += (at - middle).normalized() * rough * (_lot(k, i + 120) - 0.35) * 1.1
			line.append(at)
			some.append(one[1])
			day.append(one[2])
		places.append(line)
		violet.append(some)
		days.append(day)
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var edges := PackedVector2Array()
	for j in to - from:
		var k := from + j
		var s := k * RING
		var middle := track.place(s, 0.0, 3.0)
		var rib := _rib(s + RING * 0.5)
		var zone := smoothstep(0.1, 0.8, sin(s / 19.0 + 1.0)) * 0.55
		for i in PARTS:
			var four: Array[Vector2i] = [Vector2i(j, i), Vector2i(j + 1, i), Vector2i(j + 1, i + 1), Vector2i(j, i + 1)]
			# some pairs of triangles look like one big face
			var one_way := _lot(k, i + 160) < 0.5
			var line := 0.25 + 0.75 * _lot(k, i + 280)
			var corners := PackedInt32Array([0, 1, 2, 2, 3, 0] if one_way else [1, 2, 3, 3, 0, 1])
			for half: int in [0, 3]:
				var a := four[corners[half]]
				var b := four[corners[half + 1]]
				var c := four[corners[half + 2]]
				var pa := places[a.x][a.y]
				var pb := places[b.x][b.y]
				var pc := places[c.x][c.y]
				if fork and fork.in_hall((pa + pb + pc) / 3.0):  # the way to the old mine
					continue
				var normal := (pb - pa).cross(pc - pa).normalized()
				var turned := normal.dot(middle - pa) < 0.0
				if turned:
					normal = -normal
				var up := sin(PI * (i + 0.5) / PARTS)
				var light := 0.06 + 0.50 * maxf(0.0, normal.dot(Vector3(-0.25, 0.30, 0.92))) + 0.42 * rib + 0.28 * _lot(k * 2 + half, i + 200) + 0.10 * up
				var color := DARK.lerp(MIDDLE, clampf(light * 2.0, 0.0, 1.0)).lerp(LIGHT, clampf(light * 1.5 - 0.62, 0.0, 1.0))
				var purple := (violet[a.x][a.y] + violet[b.x][b.y] + violet[c.x][c.y]) / 3.0
				color = color.lerp(PURPLE.lerp(PINK, clampf(light * 1.3 - 0.35 + 0.5 * purple, 0.0, 1.0)), maxf(purple, zone * (0.4 + 0.6 * _lot(k + half, i + 240))))
				var day := (days[a.x][a.y] + days[b.x][b.y] + days[c.x][c.y]) / 3.0
				color = color.lerp(Color.WHITE if day > 0.45 else DAY, smoothstep(0.02, 0.25, day))
				if i == 0 or i == PARTS - 1:
					color = color.lerp(ground, 0.35)
				color = color.srgb_to_linear()
				# front faces are clockwise
				var order: Array[Vector3] = [pa, pb, pc]
				var marks: Array[Color] = [Color(color, 1.0), Color(color, 0.0), Color(color, 0.0)]
				# alpha: far from the edge b-c, x: how bright the lines of this pair are, y: from a-b
				var far: Array[Vector2] = [Vector2(line, 0), Vector2(line, 0), Vector2(line, 1)]
				for corner: int in ([0, 1, 2] if turned else [0, 2, 1]):
					points.append(order[corner])
					normals.append(normal)
					colors.append(marks[corner])
					edges.append(far[corner])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = edges
	box.append(arrays)


# --- the ways in and out ---

func enter(track: SlideTrack, s: float, first: bool) -> void:
	if not first:
		_front(track, s)


func leave(track: SlideTrack, s: float) -> void:
	_front(track, s - 1.5)
	# the light of the next world
	var plane := QuadMesh.new()
	plane.size = Vector2(3.0 * track.half_at(s) + 14.0, 17.0)
	plane.material = _door_look
	var node := MeshInstance3D.new()
	node.mesh = plane
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.transform = Transform3D(Basis(Vector3.UP, -track.heading(s)), track.place(s + 0.5, 0.0, 2.6))
	track.keep(node, s + 1.0)


func _front(track: SlideTrack, s: float) -> void:
	var wide := (track.half_at(s) + 3.1) / 5.7
	var all: Array[Transform3D] = [Transform3D(Basis(Vector3.UP, -track.heading(s)) * Basis.from_scale(Vector3(wide, 1.0, 1.0)), track.place(s, 0.0, 0.3))]
	track.plant(mesh("Front"), all, s + 12.0).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


# --- what stands inside ---

func scenery(track: SlideTrack, from: float, to: float) -> void:
	var forks := track.moments.filter(func(one: SlideMoment) -> bool: return one.kind == "fork" and one.from < to + 4.0 and one.to > from - 4.0)
	var fork: SlideMoment = forks[0] if forks else null
	var walls := track.grow(_walls.bind(track, floori(from / RING), ceili(to / RING), fork), from, to + 2.0, _wall_look)
	walls.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	audience(track, from, to)
	_taken.clear()
	_halls(track, from, to)
	_fun(track, from, to)
	_stones(track, from, to)
	_hanging(track, from, to)


## Is there place for something beside the track, away from the audience?
func _free(track: SlideTrack, s: float, side: float, room: float) -> bool:
	for seat: Dictionary in track.seats + _taken:
		if float(seat.u) * side > 0.0 and absf(float(seat.s) - s) < room + float(seat.get("room", 0.0)):
			return false
	return true


## The foot of the wall on this side: metres from the middle.
func _foot(track: SlideTrack, s: float, side: float) -> float:
	var at: Vector3 = _shell(track, s, PI * (0.09 if side < 0.0 else 0.91), true)[0]
	return Vector2(at.x, at.z).distance_to(Vector2(track.place(s, 0.0).x, track.place(s, 0.0).z))


## Crystals in groups with light on the snow, broken ice at the walls, stones.
func _stones(track: SlideTrack, from: float, to: float) -> void:
	var gems: Array[Array] = [[], []]
	var light: Array[Array] = [[], []]
	var shards: Array[Transform3D] = []
	var stones: Array[Transform3D] = []
	var random := track.random
	# a side cave always glows
	for n in range(floori(from / NICHE), ceili(to / NICHE)):
		var s := _niche_at(n)
		if s < maxf(from, 6.0) or s >= to or _inside(track, s) < 0.9:
			continue
		var side := _niche_side(n)
		var u := _foot(track, s, side) - 1.4
		_gems(track, gems[1], light[1], s, side * u, 1.35)
		_gems(track, gems[0], light[0], s - 2.6, side * (u - 2.6), 0.75)
	var s := maxf(from, 2.0) + random.randf_range(0.0, 4.0)
	while s < to:
		var side := -1.0 if random.randf() < 0.5 else 1.0
		var foot := _foot(track, s, side)
		var lot := random.randf()
		if lot < 0.52:
			var kind := random.randi_range(0, 1)
			var size := random.randf_range(0.8, 1.35)
			var u := maxf(track.half_at(s) + 1.5 + size, foot - 1.6 * size)
			if _free(track, s, side, 1.6 + size) or u > track.half_at(s) + 4.4:
				_gems(track, gems[kind], light[kind], s, side * u, size)
				if random.randf() < 0.6:
					_gems(track, gems[1 - kind], light[1 - kind], s + 2.3 * size, side * (u + 0.5), size * 0.6)
				if random.randf() < 0.5 and _free(track, s - 2.4, side, 2.0):
					stones.append(track.beside(s - 2.4, side * (track.half_at(s) + random.randf_range(1.9, 2.8)), random.randf_range(0.55, 0.9)))
		elif lot < 0.80:
			shards.append(track.beside(s, side * (foot - 0.3), random.randf_range(0.85, 1.45), 0.0))
			shards.append(track.beside(s + random.randf_range(1.6, 2.6), side * (foot + 0.1), random.randf_range(0.6, 1.0), 0.4))
		elif _free(track, s, side, 2.4):
			stones.append(track.beside(s, side * (track.half_at(s) + random.randf_range(2.1, 3.6)), random.randf_range(0.7, 1.15)))
		s += random.randf_range(2.6, 6.2)
	for i in 2:
		_plant(track, mesh(["Crystals", "Violet"][i]), gems[i], to + 4.0)
		_plant(track, _glow[i], light[i], to + 4.0)
	_plant(track, mesh("Shard"), shards, to + 4.0)
	_plant(track, mesh("Stone"), stones, to + 4.0)


func _plant(track: SlideTrack, what: Mesh, all: Array, to: float) -> void:
	var many: Array[Transform3D] = []
	many.assign(all)
	var node := track.plant(what, many, to)
	if node and (what is PlaneMesh or what == mesh("Stone")):
		node.visibility_range_end = 115.0
	if node:  # it is light everywhere here
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _gems(track: SlideTrack, gems: Array, light: Array, s: float, u: float, size: float) -> void:
	gems.append(track.beside(s, u, size, track.random.randf_range(-0.5, 0.5)))
	var at := track.beside(s - 0.4, u - signf(u) * 0.7 * size, size, 0.0)
	at.origin.y += 0.15 * size + 0.14
	light.append(at)


## Icicles: never lower than the camera in a jump. The long ones hang beside the way.
func _hanging(track: SlideTrack, from: float, to: float) -> void:
	var all: Array[Transform3D] = []
	var random := track.random
	var s := maxf(from, 0.0)
	while s < to:
		var turn := PI * random.randf_range(0.22, 0.78)
		var one := _shell(track, s, turn, true)
		var top: Vector3 = one[0]
		var ice := track.place(s, 0.0)
		var side := Vector2(top.x - ice.x, top.z - ice.z).length()
		var room := top.y - ice.y - (5.7 if side < track.half_at(s) + 1.6 else 4.0)
		if float(one[2]) < 0.05 and room > 0.7:
			var long := minf(room, random.randf_range(1.0, 3.4))
			all.append(Transform3D(Basis(Vector3.UP, random.randf_range(-0.4, 0.4)).scaled_local(Vector3(0.65 + long * 0.22, long, 0.65 + long * 0.22)), top + Vector3(0, 0.35, 0)))
		s += random.randf_range(0.9, 2.6)
	_plant(track, mesh("Icicles"), all, to + 2.0)


## Beams of light under the holes in the ceiling, and the light on the ice.
func _halls(track: SlideTrack, from: float, to: float) -> void:
	for n in range(floori(from / HALL) - 1, ceili(to / HALL) + 1):
		var s := _hall_at(n)
		if s < maxf(from, 12.0) or s >= to or _inside(track, s) < 0.95:
			continue
		if _beams == null:
			_beams = _beam_mesh()
		var beams := MeshInstance3D.new()
		beams.mesh = _beams
		beams.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		beams.transform = Transform3D(Basis(Vector3.UP, -track.heading(s)), track.place(s, 0.0))
		track.keep(beams, s)
		var pool := MeshInstance3D.new()
		pool.mesh = _pool(track, s)
		pool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		track.keep(pool, s + 6.0)


## Five slanting beams, one above another in depth; the penguin goes through them.
func _beam_mesh() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for beam: Array in [[-1.7, -5.2, 0.7, 1.5, -1.0], [-0.6, -1.9, 0.6, 1.3, 0.6], [0.4, 0.9, 0.5, 1.0, -0.4], [1.3, 3.6, 0.7, 1.5, 1.1], [2.0, 6.0, 0.4, 0.9, -1.6]]:
		var corners: Array[Vector3] = [Vector3(beam[0] - beam[2], 15.0, beam[4]), Vector3(beam[0] + beam[2], 15.0, beam[4]), Vector3(beam[1] + beam[3], 0.1, beam[4]), Vector3(beam[1] - beam[3], 0.1, beam[4])]
		for i: int in [0, 1, 2, 2, 3, 0]:
			tool.set_uv(Vector2(1.0 if i in [1, 2] else 0.0, 1.0 if i > 1 else 0.0))
			tool.add_vertex(corners[i])
	tool.set_material(_beam_look)
	return tool.commit()


## A round light lying on the ice, as bent as the ice is.
func _pool(track: SlideTrack, s: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var half := track.half_at(s)
	for j in 9:
		for i in 7:
			tool.set_uv(Vector2(i / 6.0, j / 8.0))
			tool.add_vertex(track.place(s + 5.0 - j * 1.25, (i / 3.0 - 1.0) * half, 0.05))
	for j in 8:
		for i in 6:
			var p := j * 7 + i
			for k: int in [p, p + 1, p + 7, p + 1, p + 8, p + 7]:
				tool.add_index(k)
	tool.set_material(_pool_look)
	return tool.commit()


# --- surprises: sleeping bats, a cart full of crystals, a narwhal ---

func _fun(track: SlideTrack, from: float, to: float) -> void:
	for n in range(floori(from / FUN), ceili(to / FUN)):
		var s := n * FUN + 28.0
		if s < maxf(from, 12.0) or s >= to or _inside(track, s) < 1.0:
			continue
		var side := -1.0 if track.random.randf() < 0.5 else 1.0
		match posmod(n, 3):
			0:
				_bats(track, s, side)
			1:
				_cart(track, s, side)
			_:
				_narwhal(track, s, side)


## Three bats hang from the ceiling and swing in their sleep.
func _bats(track: SlideTrack, s: float, side: float) -> void:
	for i in 3:
		var at := s + i * 1.7
		var top: Vector3 = _shell(track, at, PI * (0.5 + side * (0.17 + 0.05 * (i % 2))), true)[0]
		var size: float = [1.5, 1.2, 0.9][i]
		var node := _thing(track, "Bat", at)
		node.position = top + Vector3(0, 0.1, 0)
		node.scale = Vector3.ONE * size
		node.rotation = Vector3(0, -track.heading(at) - side * 0.35, -0.13)
		if node.is_inside_tree():
			var swing := node.create_tween().set_loops().set_trans(Tween.TRANS_SINE)
			swing.tween_property(node, "rotation:z", 0.13, 1.1 + i * 0.15)
			swing.tween_property(node, "rotation:z", -0.13, 1.1 + i * 0.15)


func _clear(track: SlideTrack, s: float, side: float, room: float) -> float:
	for i in 14:
		for way: float in [side, -side]:
			if _free(track, s + i, way, room):
				return (s + i) * way
	return 0.0


## A cart with crystals rolls to and fro on its rails.
func _cart(track: SlideTrack, s: float, side: float) -> void:
	var found := _clear(track, s, side, 9.0)
	if found == 0.0:
		return
	side = signf(found)
	s = absf(found)
	_taken.append({"s": s, "u": side, "room": 5.0})
	var rails: Array[Transform3D] = []
	for i in 7:
		rails.append(_on_rails(track, s - 4.5 + i * 1.5, side))
	track.plant(mesh("Rail"), rails, s + 6.0).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var node := _thing(track, "Cart", s + 5.0)
	node.transform = _on_rails(track, s - 3.6, side)
	if node.is_inside_tree():
		var way: Array[Transform3D] = []
		for i in 9:
			way.append(_on_rails(track, s - 3.6 + i * 0.9, side))
		var roll := node.create_tween().set_loops().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		var move := func(t: float) -> void: node.transform = way[mini(int(t), 7)].interpolate_with(way[mini(int(t), 7) + 1], t - mini(int(t), 7))
		roll.tween_method(move, 0.0, 8.0, 2.6)
		roll.tween_method(move, 8.0, 0.0, 2.6)


func _on_rails(track: SlideTrack, s: float, side: float) -> Transform3D:
	var u := side * (track.half_at(s) + 2.2)
	var at := track.beside(s, u, 1.0, 0.0)
	var next := track.beside(s + 0.5, u, 1.0, 0.0)
	return Transform3D(Basis.looking_at(next.origin - at.origin), at.origin + Vector3(0, 0.24, 0))


## A narwhal looks out of a hole in the ice and goes down again.
func _narwhal(track: SlideTrack, s: float, side: float) -> void:
	var found := _clear(track, s, side, 3.0)
	if found == 0.0:
		return
	side = signf(found)
	s = absf(found)
	_taken.append({"s": s, "u": side, "room": 1.5})
	var spot := track.beside(s, side * (track.half_at(s) + 2.4), 1.0, 0.0)
	var pool: Array[Transform3D] = [spot.translated(Vector3(0, 0.1, 0))]
	track.plant(mesh("Pool"), pool, s + 3.0)
	var node := _thing(track, "Narwhal", s + 2.0)
	node.transform = spot.rotated_local(Vector3.UP, -side * 0.5)
	node.position.y -= 0.1
	if node.is_inside_tree():
		var high := node.position.y
		var bob := node.create_tween().set_loops().set_trans(Tween.TRANS_SINE)
		bob.tween_property(node, "position:y", high + 0.75, 1.2)
		bob.tween_interval(0.8)
		bob.tween_property(node, "position:y", high - 0.1, 1.3)


func _thing(track: SlideTrack, what: String, to: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh(what)
	node.visibility_range_end = 80.0
	if what != "Cart":
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	track.keep(node, to)
	return node


# --- glittering dust round the camera ---

func around() -> Node3D:
	var speck := QuadMesh.new()
	speck.size = Vector2(0.15, 0.15)
	speck.material = _material("cave_dust")
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = speck
	many.instance_count = 150
	for i in many.instance_count:
		many.set_instance_transform(i, Transform3D())
		many.set_instance_custom_data(i, Color(_lot(i, 1), _lot(i, 2), _lot(i, 3)))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-20, -20, -20), Vector3(40, 40, 40))
	return node


func breathe(node: Node3D, part: float, _time: float) -> void:
	((node as MultiMeshInstance3D).multimesh.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter("part", part)
