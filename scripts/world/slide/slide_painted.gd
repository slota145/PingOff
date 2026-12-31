class_name SlidePainted
extends SlideTheme
## A climate whose models have painted points (tools/blender/slide_paint.py): the pirates and the sweets. What stands along the track is
## collected with put() and planted at once; the horizon and the clouds of around() go with the camera.

## Things of the horizon: no fog, the haze is painted on them.
const FAR: Array[String] = ["FarIsle", "FarShip", "FarSweets", "Cloud", "FarVolcano", "FarPlanet", "FarTeal", "FarMoon", "Comet", "FarReef", "FarKelp", "FarCastle", "FarHills", "FarRoom"]

## These throw no shadow: far in the sea or low, nobody misses it, and it costs as much as the thing itself.
const SHY: Array[String] = ["Iceberg", "Isle", "Cake", "IceCream", "Sprinkles", "Crumbs", "Puddle", "Gumdrops", "Marshmallows", "Flagline", "Crate", "StoneA", "StoneB", "StoneC", "HoopA", "HoopB", "HoopC", "Grass", "TreeFar", "Weeds", "Shells", "BowA", "BowB", "BowC"]

## How dull the painted things are: sugar shines.
var rough := 0.82
## The material of the horizon.
var _haze: StandardMaterial3D
var _lot: Dictionary[String, Array] = {}
## Where a floor lies that takes the place of the sea.
const FLOOR := -0.8
## Arches over the way are stretched like this, so that the eye passes under them also from the air.
const HIGHER := Vector3(1.0, 1.28, 1.0)
var _floor: ShaderMaterial
static var _bubble: ArrayMesh


func dress_up() -> void:
	for thing: String in _models:
		var model := _models[thing]
		for i in model.get_surface_count():
			var look := model.surface_get_material(i) as StandardMaterial3D
			if look == null:  # a shader of its own from the ride before: the models stay in memory
				continue
			look.vertex_color_use_as_albedo = true
			if look.resource_name in ["paint", "paint_both"]:
				look.roughness = rough
			if look.resource_name in ["paint_glow", "glow_both"]:
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				if thing in FAR:
					if _haze == null:
						_haze = look.duplicate()
						_haze.disable_fog = true
					model.surface_set_material(i, _haze)


# --- along the track ---

func put(thing: String, at: Transform3D) -> void:
	if not _lot.has(thing):
		_lot[thing] = []
	_lot[thing].append(at)


## Everything collected so far goes into the world.
func plant_all(track: SlideTrack, to: float) -> void:
	for thing in _lot:
		var all: Array[Transform3D] = []
		all.assign(_lot[thing])
		var many := track.plant(mesh(thing), all, to + 9.0)
		if thing in SHY:
			many.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_lot.clear()


## On the snow: side = -1 or 1, out = metres from the edge of the ice; turn = 0 looks to the penguin that comes, 1 a bit to the ice, INF anywhere.
func by(track: SlideTrack, thing: String, s: float, side: float, out: float, size := 1.0, turn := INF) -> void:
	put(thing, track.beside(s, side * (track.half_at(s) + maxf(out, 0.9)), size, turn if turn == INF else -side * turn))


## In the sea, out = metres from the shore.
func afloat(track: SlideTrack, s: float, side: float, out: float, size := 1.0, turn := INF, deep := 0.0) -> Transform3D:
	var at := track.place(s, side * (track.shore(s, side) + out))
	at.y = -1.0 - deep
	return Transform3D(Basis(Vector3.UP, track.random.randf() * TAU if turn == INF else -side * turn - track.heading(s)).scaled(Vector3.ONE * size), at)


## Is there no audience on this side here?
func calm(track: SlideTrack, s: float, side: float, room := 8.0) -> bool:
	for seat in track.seats:
		if absf(float(seat.s) - s) < room and float(seat.u) * side > 0.0:
			return false
	return true


## The places first, first + gap, ... of this climate that are in this piece.
static func every(track: SlideTrack, from: float, to: float, gap: float, first: float) -> Array[float]:
	var all: Array[float] = []
	var place := track.border(from) - SlideTrack.LEVEL + first
	while place < to:
		if place >= from:
			all.append(place)
		place += gap
	return all


## A single thing that moves: give its tween to move.
func alive(track: SlideTrack, thing: String, at: Transform3D, to: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh(thing)
	node.transform = at
	if thing in ["Ship", "Whale"]:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	track.keep(node, to)
	return node


## The floor in place of the sea (slide_floor.gdshader), high = where it lies. At the borders of the climate it goes down into the sea like a beach.
func ground_floor(track: SlideTrack, from: float, to: float, kind: int) -> void:
	if _floor == null:
		_floor = ShaderMaterial.new()
		_floor.shader = load("res://assets/shaders/slide_floor.gdshader")
		_floor.set_shader_parameter("kind", kind)
	var rows: Array[Vector2] = []
	var end := track.border(from + 0.1)
	if from < 1.0:
		rows.append(Vector2(-30.0, FLOOR))
	elif from < end - SlideTrack.LEVEL + 0.5:
		rows.append(Vector2(from - 7.0, -1.6))
	rows.append(Vector2(from, FLOOR))
	rows.append(Vector2(to, FLOOR))
	if to > end - 0.5:
		rows.append(Vector2(to + 7.0, -1.6))
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var corners := PackedInt32Array()
	for row in rows:
		for x: float in [-170.0, 170.0]:
			points.append(Vector3(x, row.y, -row.x))
			normals.append(Vector3.UP)
	for k in rows.size() - 1:
		corners.append_array([2 * k, 2 * k + 2, 2 * k + 1, 2 * k + 1, 2 * k + 2, 2 * k + 3])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = corners
	var plane := ArrayMesh.new()
	plane.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	plane.surface_set_material(0, _floor)
	var node := MeshInstance3D.new()
	node.mesh = plane
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	track.keep(node, to + 8.0)


## On that floor, out = metres from the shore.
func on_floor(track: SlideTrack, s: float, side: float, out: float, size := 1.0, turn := INF) -> Transform3D:
	var at := afloat(track, s, side, out, size, turn)
	at.origin.y = FLOOR - 0.05
	return at


## A clear bubble with a shine on it, 1 m wide.
static func bubble() -> Mesh:
	if _bubble == null:
		_bubble = ArrayMesh.new()
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		var ring := func(inner: float, outer: float, a: Color, b: Color, from: float, to: float, steps: int) -> void:
			for i in steps:
				var p := from + (to - from) * i / steps
				var q := from + (to - from) * (i + 1) / steps
				for corner: Array in [[p, inner, a], [p, outer, b], [q, outer, b], [p, inner, a], [q, outer, b], [q, inner, a]]:
					tool.set_color(corner[2])
					tool.add_vertex(Vector3(cos(corner[0]) * corner[1], sin(corner[0]) * corner[1], 0))
		ring.call(0.0, 0.36, Color(0.75, 0.96, 1.0, 0.07), Color(0.75, 0.96, 1.0, 0.13), 0.0, TAU, 14)
		ring.call(0.36, 0.46, Color(0.75, 0.96, 1.0, 0.13), Color(0.88, 1.0, 1.0, 0.75), 0.0, TAU, 14)
		ring.call(0.46, 0.50, Color(0.88, 1.0, 1.0, 0.75), Color(0.88, 1.0, 1.0, 0.0), 0.0, TAU, 14)
		ring.call(0.27, 0.35, Color(1, 1, 1, 0.95), Color(1, 1, 1, 0.95), 1.9, 2.75, 4)
		_bubble = tool.commit()
		var look := StandardMaterial3D.new()
		look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		look.vertex_color_use_as_albedo = true
		look.cull_mode = BaseMaterial3D.CULL_DISABLED
		look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		look.billboard_keep_scale = true
		_bubble.surface_set_material(0, look)
	return _bubble


# --- round the camera ---

## Copies of far things: [degrees to the right of the way, metres away, height above the sea, size, flip].
func horizon(to: Node3D, thing: String, places: Array[Array]) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = mesh(thing)
	many.instance_count = places.size()
	for i in places.size():
		var a := deg_to_rad(float(places[i][0]))
		var size: float = places[i][3]
		var at := Vector3(sin(a) * float(places[i][1]), float(places[i][2]) - 4.5, -cos(a) * float(places[i][1]))
		many.set_instance_transform(i, Transform3D(Basis(Vector3.UP, -a).scaled(Vector3.ONE * size), at))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	if thing == "FarMoon":  # its face must not melt away in the distance
		node.lod_bias = 24.0
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	to.add_child(node)


## The first child of around() is the horizon: it comes up from the sea; the second the clouds: they come down.
func breathe(node: Node3D, part: float, time: float) -> void:
	var soft := smoothstep(0.0, 1.0, part)
	# painted for the light of the first round: in another light (or coming from the night) it takes the colour of the air
	var air := (node.get_parent() as SlideClimate).world.fog_light_color
	var usual: Color = moods[0][1]
	if _haze:
		_haze.albedo_color = Color(minf(air.r / usual.r, 1.2), minf(air.g / usual.g, 1.2), minf(air.b / usual.b, 1.2))
	(node.get_child(0) as Node3D).position.y = -34.0 * (1.0 - soft)
	(node.get_child(1) as Node3D).position = Vector3(6.0 * sin(time * 0.03), 90.0 * (1.0 - soft), 0)
