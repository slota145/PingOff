class_name KartLook
extends RefCounted
## What a kart wears: other wheels, paint, a sticker, something on the back and smoke. A look is {kind: id}, without a kind everything is as it was made.
## Prices: Catalog.KART_LOOKS. Models: tools/blender/kart_looks.py; where stickers and tails sit: tools/blender/kart_stickers.py.

const KINDS: Array[String] = ["wheel", "paint", "sticker", "tail", "smoke"]
const MODEL := "res://assets/models/kart/%s_%s.glb"
const PLACES := "res://assets/models/kart/looks.json"
const SKINS := "res://assets/models/kart/stickers.glb"
const PAINTS: Dictionary[String, Color] = {"red": Color("#f0342f"), "orange": Color("#ff8a1c"), "yellow": Color("#ffd21f"), "green": Color("#3fc24a"), "mint": Color("#4fdcc0"),
	"blue": Color("#2f86f5"), "violet": Color("#8c4be8"), "pink": Color("#ff6fb8"), "white": Color("#f4f7ff"), "black": Color("#3b404f"), "gold": Color("#ffbd17"), "rainbow": Color.WHITE}
## Which colours of a kart are its paint: hue from, to (degrees), saturation from, to, value from, to; then the saturation and value of its plain paint.
const OLD: Dictionary[String, Array] = {
	"red": [335, 372, 0.4, 1.0, 0.2, 1.0, 0.8, 0.9], "sledge": [8, 45, 0.25, 1.0, 0.2, 1.0, 0.52, 0.68], "fish": [12, 50, 0.42, 1.0, 0.3, 1.0, 0.75, 0.96],
	"bath": [0, 360, 0.0, 0.2, 0.62, 1.0, 0.0, 0.92], "egg": [0, 360, 0.0, 0.24, 0.78, 1.0, 0.0, 0.94], "rocket": [335, 372, 0.4, 1.0, 0.2, 1.0, 0.8, 0.9],
	"pirate": [8, 38, 0.3, 1.0, 0.2, 1.0, 0.55, 0.66], "donut": [300, 352, 0.15, 0.75, 0.6, 1.0, 0.45, 0.97], "dino": [80, 155, 0.35, 1.0, 0.3, 1.0, 0.68, 0.8],
	"fire": [335, 372, 0.4, 1.0, 0.2, 1.0, 0.82, 0.88], "monster": [195, 230, 0.4, 1.0, 0.3, 1.0, 0.75, 0.93], "royal": [33, 52, 0.45, 1.0, 0.3, 1.0, 0.7, 0.93],
	"plow": [180, 220, 0.12, 1.0, 0.4, 1.0, 0.4, 0.93], "blocks": [0, 360, 0.4, 1.0, 0.3, 1.0, 0.72, 0.88], "log": [10, 42, 0.45, 1.0, 0.15, 1.0, 0.62, 0.48],
	"hover": [240, 295, 0.25, 1.0, 0.25, 1.0, 0.62, 0.74]}
## The light below a kart without wheels, by its wheels.
const HAZES: Dictionary[String, Color] = {"donut": Color("#ff8fd0"), "melon": Color("#7be07a"), "star": Color("#ffd23c"), "daisy": Color("#fff2a8"), "snow": Color("#ff7a7a"), "orange": Color("#ffa53c"),
	"neon": Color("#4f8dff"), "cookie": Color("#e0a56a")}
const SMOKES: Dictionary[String, Dictionary] = {
	"hearts": {"shapes": ["heart"], "tints": ["#ff6fa6", "#ff3f7f", "#ff9cc4"], "up": 1.5},
	"stars": {"shapes": ["star"], "tints": ["#ffe14d", "#ffc21f", "#fff3a8"], "up": 0.8},
	"bubbles": {"shapes": ["bubble"], "tints": ["#c9f3ff", "#ffd9f6", "#d8ffe9"], "up": 1.8},
	"confetti": {"shapes": ["paper"], "tints": ["#ff4d4d", "#ffd23c", "#3fa9ff", "#43c463", "#b45cff"], "up": -1.5},
	"fish": {"shapes": ["fish"], "tints": ["#ff8a2a", "#58c8ff", "#ffd23c"], "up": 0.4},
	"fire": {"shapes": ["drop"], "tints": ["#ffd23c", "#ff8a1f", "#ff5a1f"], "up": 2.2},
	"rainbow": {"shapes": ["ball"], "tints": ["#ff4d4d", "#ff9a2a", "#ffe03c", "#4bd05f", "#3f9dff", "#9a5cff"], "up": 0.5}}

static var _places: Dictionary = {}
static var _films: Dictionary[String, Material] = {}
## The last painted meshes: the same kart is built again and again.
static var _kept: Dictionary[String, Mesh] = {}


## Any look, put right: only what there is.
static func known(saved: Variant) -> Dictionary:
	var out := {}
	if saved is Dictionary:
		for kind in KINDS:
			var id: Variant = saved.get(kind)
			if id is String and Catalog.KART_LOOKS[kind].has(id):
				out[kind] = id
	return out


## What a rival may wear: it shows the player what there is.
static func surprise(luck: RandomNumberGenerator) -> Dictionary:
	var out := {}
	for kind: String in ["wheel", "tail"]:
		if luck.randf() < 0.6:
			var ids: Array = Catalog.KART_LOOKS[kind].keys()
			out[kind] = ids[luck.randi() % ids.size()]
	return out


static func tail_place(car: String) -> Vector3:
	if _places.is_empty():
		_places = JSON.parse_string(FileAccess.get_file_as_string(PLACES))
	var at: Array = _places[car].tail
	return Vector3(at[0], at[1], at[2])


## A wheel or a tail, painted with the colours of its points; null when there is no such model.
static func model(kind: String, id: String) -> Node3D:
	var file := MODEL % [kind, id]
	return (load(file) as PackedScene).instantiate() if ResourceLoader.exists(file) else null


static func sticker(car: String, id: String) -> MeshInstance3D:
	var all: Node3D = (load(SKINS) as PackedScene).instantiate()
	var skin := all.get_node_or_null(car) as MeshInstance3D
	var node: MeshInstance3D = null
	if skin:
		node = MeshInstance3D.new()
		node.mesh = skin.mesh
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if not _films.has(id):
			var film := StandardMaterial3D.new()
			film.albedo_texture = load("res://assets/ui/kart_sticker_%s.png" % id)
			film.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
			film.roughness = 0.6
			_films[id] = film
		node.material_override = _films[id]
	all.free()
	return node


## The same mesh in another paint.
static func painted(mesh: Mesh, car: String, paint: String) -> Mesh:
	var key := "%s %s %d" % [car, paint, mesh.get_rid().get_id()]
	if _kept.has(key):
		return _kept[key]
	var old: Array = OLD[car]
	var new_ := PAINTS[paint]
	var out := ArrayMesh.new()
	for i in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if arrays[Mesh.ARRAY_COLOR] != null:
			var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
			for k in colors.size():
				var was := colors[k].linear_to_srgb()
				var hue := was.h * 360.0
				if hue < float(old[0]):
					hue += 360.0
				if hue > float(old[1]) or was.s < float(old[2]) or was.s > float(old[3]) or was.v < float(old[4]) or was.v > float(old[5]):
					continue
				var to := Color.from_hsv(fposmod(0.98 + (points[k].z + 1.4) / 3.3, 1.0), 0.72, 1.0) if paint == "rainbow" else new_
				var pale := clampf(1.0 - was.s / float(old[6]), 0.0, 0.8) * 0.6 if float(old[6]) > 0.0 else 0.0
				var dark := clampf(was.v / float(old[7]), 0.25, 1.2)
				if car == "blocks":  # still blocks of different colours
					dark *= 0.80 + 0.42 * absf(sin(hue * 0.028))
				to = to.lerp(Color.WHITE, pale)
				colors[k] = Color(minf(to.r * dark, 1.0), minf(to.g * dark, 1.0), minf(to.b * dark, 1.0)).srgb_to_linear()
			arrays[Mesh.ARRAY_COLOR] = colors
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		out.surface_set_material(i, mesh.surface_get_material(i))
	if _kept.size() > 12:
		_kept.clear()
	_kept[key] = out
	return out


## Little pictures out of the exhaust. They fly along with the kart: left behind in the world nobody would see them at this speed.
static func smoke(id: String, places: Array[Vector3]) -> Array[CPUParticles3D]:
	var out: Array[CPUParticles3D] = []
	var look := SMOKES[id]
	if not _films.has("smoke"):
		var film := StandardMaterial3D.new()
		film.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		film.vertex_color_use_as_albedo = true
		film.vertex_color_is_srgb = true
		film.cull_mode = BaseMaterial3D.CULL_DISABLED
		film.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		film.billboard_keep_scale = true
		_films["smoke"] = film
	var points := PackedVector3Array(places)
	for shape: String in look.shapes:
		var bits := CPUParticles3D.new()
		bits.mesh = FloeSparks.outlined(shape)
		bits.material_override = _films["smoke"]
		bits.amount = 26
		bits.lifetime = 0.95
		bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
		bits.emission_points = points
		bits.local_coords = true
		bits.direction = Vector3(0, 0.28, -1)
		bits.spread = 17.0
		bits.initial_velocity_min = 2.2
		bits.initial_velocity_max = 4.2
		bits.gravity = Vector3(0, look.up, 0)
		bits.angle_min = -35.0
		bits.angle_max = 35.0
		bits.scale_amount_min = 0.11
		bits.scale_amount_max = 0.19
		var grow := Curve.new()
		for at: Vector2 in [Vector2(0, 0.3), Vector2(0.2, 1), Vector2(0.7, 0.9), Vector2(1, 0)]:
			grow.add_point(at)
		bits.scale_amount_curve = grow
		var many := Gradient.new()
		many.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
		var tints: Array = look.tints
		many.offsets = PackedFloat32Array(range(tints.size()).map(func(k: int) -> float: return float(k) / tints.size()))
		many.colors = PackedColorArray(tints.map(func(one: String) -> Color: return Color(one)))
		bits.color_initial_ramp = many
		bits.emitting = false
		bits.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		out.append(bits)
	return out


## The workshop around the platform.
static func room() -> Node3D:
	var node: Node3D = KartKit.light("shop") if ResourceLoader.exists("res://assets/models/kart/shop.glb") else Node3D.new()
	for part: Node in node.find_children("*", "GeometryInstance3D", true, false):
		(part as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for part: Node in node.find_children("Glow*", "MeshInstance3D", true, false):
		(part as MeshInstance3D).material_override = KartCar._look("spark")
	for part: Node in node.find_children("Beam*", "MeshInstance3D", true, false):
		var ray := StandardMaterial3D.new()  # light added to the picture, black is nothing
		ray.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		ray.vertex_color_use_as_albedo = true
		ray.cull_mode = BaseMaterial3D.CULL_DISABLED
		ray.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		ray.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		ray.albedo_color = Color(0.4, 0.4, 0.4)
		ray.disable_fog = true
		(part as MeshInstance3D).material_override = ray
	return node
