class_name SlideInside
extends RefCounted
## The places behind the gates of the forks (moments/fork.gd), one for every climate. The models are in assets/models/slide/inside_<id>.glb
## (tools/blender/slide_inside*.py): Hall and HallB are pieces of the hall, LONG metres long, bent here along the way; Gate stands at both ends; the
## other things stand beside the way and some of them move.

const LONG := 12.0
## loop = its noise; mood = [fog and dark, light, its strength, light of the shade];
## things = [model, share of the hall, metres to the right, metres up from the ice, turned, how it moves, how big].
const PLACES: Dictionary[String, Dictionary] = {
	"mountain": {"loop": "fire", "mood": ["#7fb4dc", "#fff0d8", 0.80, "#c4dcf6"]},
	"dino": {"loop": "slide_lava_loop", "mood": ["#7a2a14", "#ffd0a8", 0.75, "#f0b498"]},
	"space": {"loop": "slide_station_loop", "mood": ["#5f7fa8", "#ffffff", 0.75, "#c4d4ee"]},
	"pirate": {"loop": "slide_hold_loop", "mood": ["#4a2c18", "#fff0d0", 0.85, "#e4cbb0"]},
	"reef": {"loop": "slide_sub_loop", "mood": ["#8a6420", "#fff8e0", 0.85, "#ece0c4"]},
	"aurora": {"loop": "slide_palace_loop", "mood": ["#2a4a94", "#eefaff", 0.75, "#b0c8f4"]},
	"toys": {"loop": "music_box", "mood": ["#a87848", "#fff6e0", 0.80, "#e8d4b8"]},
	"cave": {"loop": "fire", "mood": ["#2c2228", "#ffe8c8", 0.80, "#cfc0b8"]},
	"candy": {"loop": "slide_works_loop", "mood": ["#5a2c20", "#fff0e0", 0.80, "#e8ccbc"]},
	"ghosts": {"loop": "fire", "mood": ["#3a3058", "#fff0dc", 0.75, "#c0b4dc"]},
}


static func mood(id: String) -> Array:
	var row: Array = PLACES[id].mood
	return [Color(row[0]), Color(row[1]), row[2], Color(row[3])]


static func build(track: Node3D, theme: SlideTheme, way: SlideMoment) -> void:
	var models := theme.inside_models()
	var hall: Vector2 = way.hall
	var many := maxi(1, roundi((hall.y - hall.x) / LONG))
	var one := (hall.y - hall.x) / many
	for which: String in ["Hall", "HallB"]:
		var mesh := models[which]
		for i in mesh.get_surface_count():
			var key := "%s%s%d" % [theme.id, which, i]
			if not _arrays.has(key):  # read once and here: that takes time, and the other threads get only numbers
				_arrays[key] = mesh.surface_get_arrays(i)
			var arrays: Array = _arrays[key]
			for k in many:
				if (k % 2 == 0) == (which == "Hall"):
					var node: MeshInstance3D = track.grow(bend.bind(arrays, way, hall.x + k * one, one / LONG), way.from + 40.0, way.to + 4.0, mesh.surface_get_material(i))
					node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for end: float in [0.0, 1.0]:
		var gate := MeshInstance3D.new()
		gate.mesh = models["Gate"]
		gate.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		gate.transform = way.frame(lerpf(hall.x, hall.y, end)) * Transform3D(Basis(Vector3.UP, PI * end), Vector3.ZERO)
		track.keep(gate, way.to + 4.0, true)
	for row: Array in things(theme.id, models):
		var node := MeshInstance3D.new()
		node.mesh = models[row[0]]
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.visibility_range_end = 110.0
		node.transform = way.frame(lerpf(hall.x, hall.y, row[1])) * Transform3D(Basis(Vector3.UP, row[4]).scaled(Vector3.ONE * float(row[6])), Vector3(row[2], row[3], 0))
		track.keep(node, way.to + 4.0, true)
		if row[5] != "":
			_moves(node, row[5], float(row[1]) * 7.0)


## The places of the things: meta data of the models, so that they are together with them: tools/blender writes assets/models/slide/inside.json.
static func things(id: String, models: Dictionary[String, Mesh]) -> Array:
	var all: Array = _plan().get(id, [])
	return all.filter(func(row: Array) -> bool: return models.has(row[0]))


static var _all: Dictionary = {}
static var _arrays: Dictionary[String, Array] = {}


static func _plan() -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/slide/inside.json"))
	return _all


static func _moves(node: Node3D, how: String, shift: float) -> void:
	var home := node.transform
	var go := node.create_tween().set_loops()
	match how:
		"spin", "back":
			var way := 1.0 if how == "spin" else -1.0
			go.tween_method(func(t: float) -> void: node.transform = home * Transform3D(Basis(Vector3.BACK, way * t), Vector3.ZERO), 0.0, TAU, 5.0)
		"swing":
			go.tween_method(func(t: float) -> void: node.transform = home * Transform3D(Basis(Vector3.BACK, 0.10 * sin(t + shift)), Vector3.ZERO), 0.0, TAU, 3.2)
		"roll":
			go.tween_method(func(t: float) -> void: node.transform = home * Transform3D(Basis.IDENTITY, Vector3(0.0, 0.03 * absf(sin(t * 9.0)), 5.0 * sin(t + shift))), 0.0, TAU, 7.0)
		"bob":
			go.tween_method(func(t: float) -> void: node.transform = home * Transform3D(Basis(Vector3.BACK, 0.05 * sin(t * 2.0)), Vector3(0.0, 0.25 * sin(t + shift), 0.0)), 0.0, TAU, 3.0)


## Bends a piece of the hall along the way, on another thread.
static func bend(box: Array, arrays: Array, way: SlideMoment, from: float, stretch: float) -> void:
	var points: PackedVector3Array = (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
	var normals: PackedVector3Array = (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array).duplicate()
	var still: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var frames: Dictionary[int, Transform3D] = {}
	for i in points.size():
		var p := points[i]
		if still[i].x > 0.01:  # windows, boxes...: these stay straight as a whole
			var own := still[i].x * 32.0 - 1.0
			var spot := roundi(own * 50.0)
			if not frames.has(-spot - 1):
				frames[-spot - 1] = way.frame(from + spot / 50.0 * stretch)
			var here := frames[-spot - 1]
			points[i] = here * Vector3(p.x, p.y, p.z + spot / 50.0)
			normals[i] = here.basis * normals[i]
			continue
		var key := roundi(-p.z * 50.0)
		if not frames.has(key):
			frames[key] = way.frame(from - p.z * stretch)
		var there := frames[key]
		points[i] = there * Vector3(p.x, p.y, 0.0)
		normals[i] = there.basis * normals[i]
	var all := []
	all.resize(Mesh.ARRAY_MAX)
	all[Mesh.ARRAY_VERTEX] = points
	all[Mesh.ARRAY_NORMAL] = normals
	all[Mesh.ARRAY_COLOR] = arrays[Mesh.ARRAY_COLOR]
	all[Mesh.ARRAY_INDEX] = arrays[Mesh.ARRAY_INDEX]
	box.append(all)
