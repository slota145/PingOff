class_name SlidePainted
extends SlideTheme
## A climate whose models have painted points (tools/blender/slide_paint.py): the pirates and the sweets. What stands along the track is
## collected with put() and planted at once; the horizon and the clouds of around() go with the camera.

## Things of the horizon: no fog, the haze is painted on them.
const FAR: Array[String] = ["FarIsle", "FarShip", "FarSweets", "Cloud", "FarVolcano", "FarPlanet", "FarTeal", "FarMoon", "Comet"]

## These throw no shadow: far in the sea or low, nobody misses it, and it costs as much as the thing itself.
const SHY: Array[String] = ["Iceberg", "Isle", "Cake", "IceCream", "Sprinkles", "Crumbs", "Puddle", "Gumdrops", "Marshmallows", "Flagline", "Crate", "StoneA", "StoneB", "StoneC", "HoopA", "HoopB", "HoopC"]

## How dull the painted things are: sugar shines.
var rough := 0.82
## The material of the horizon.
var _haze: StandardMaterial3D
var _lot: Dictionary[String, Array] = {}


func dress_up() -> void:
	for thing: String in _models:
		var model := _models[thing]
		for i in model.get_surface_count():
			var look := model.surface_get_material(i) as StandardMaterial3D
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
