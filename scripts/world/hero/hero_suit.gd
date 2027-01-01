class_name HeroSuit
extends RefCounted
## Dresses any penguin as a hero: a painted suit wrapped round the measured body (assets/ui/suit_<hero>.png, tools/ui/make_suits.py), sleeves, boots, and things from
## the wardrobe in the colours of the hero. A penguin is dressed once; for another suit take a fresh one.

## wears: thing from the wardrobe -> colour; sleeve, boot: colour of wings and feet
const SUITS: Dictionary[String, Dictionary] = {
	"captain": {"sleeve": Color("#3484e0"), "boot": Color("#f5872a"), "wears": {"mask": Color("#2f78d6"), "cape": Color("#ff7f27")}},
	"rope": {"sleeve": Color("#8a52cf"), "boot": Color("#7cc930"), "wears": {"goggles": Color("#86d637")}},
	"ice": {"sleeve": Color("#e4f5fd"), "boot": Color("#7ccbf0"), "wears": {"icecrown": Color.WHITE, "cape": Color("#a5dcf5")}},
	"bugs": {"sleeve": Color("#353d52"), "boot": Color("#f5922e"), "wears": {"bughelmet": Color.WHITE}},
	"wave": {"sleeve": Color("#2fb6c0"), "boot": Color("#f5922e"), "wears": {"bubble": Color.WHITE, "cape": Color("#4fcfd3")}},
}
const GLOW := 0.28
const ROUND := 32
const ROWS := 12

static var _wraps: Dictionary[String, Mesh] = {}
static var _looks: Dictionary[String, StandardMaterial3D] = {}
static var _bubble: StandardMaterial3D


static func look(color: Color, rough := 0.6) -> StandardMaterial3D:
	var key := color.to_html()
	if not _looks.has(key):
		var out := StandardMaterial3D.new()
		out.albedo_color = color
		out.roughness = rough
		out.cull_mode = BaseMaterial3D.CULL_DISABLED
		out.emission_enabled = true  # a hero never stands in the dark
		out.emission = color
		out.emission_energy_multiplier = GLOW
		_looks[key] = out
	return _looks[key]


static func wear(who: Penguin, hero: String) -> void:
	var suit: Dictionary = SUITS[hero]
	var body := who.part("Body") as MeshInstance3D
	# its own scarf, bow or wings stay at home; hair stays
	for child in body.get_children():
		if child is Node3D and not "Hair" in str(child.name):
			(child as Node3D).hide()
	Wear.dress(who, suit.wears.keys())
	WearBody.undress(who, ["cape", "backpack", "basket", "bowtie"] + suit.wears.keys())
	for thing in who._holds:  # both wings are free
		thing.hide()
	who._holds.clear()
	who._hold_rest.clear()
	for id: String in suit.wears:
		if not who.clothes.has(id):
			continue
		var cloth: Node3D = who.clothes[id]
		for part: MeshInstance3D in cloth.find_children("*", "MeshInstance3D", true, false):
			if part.name.begins_with("Glass"):
				part.material_override = _glass()
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif id in ["icecrown", "bughelmet", "bubble"]:
				for i in part.mesh.get_surface_count():
					(part.mesh.surface_get_material(i) as StandardMaterial3D).vertex_color_use_as_albedo = true
			elif id == "goggles":
				_tint(part, suit.wears[id])
			else:
				part.material_override = look(suit.wears[id])
	var wrap := MeshInstance3D.new()
	wrap.name = "HeroSuit"
	wrap.mesh = _wrap(who.species)
	wrap.material_override = _cloth(hero)
	body.add_child(wrap)
	for wing: String in ["WingL", "WingR"]:
		for part in _meshes(who.part(wing)):
			part.material_override = look(suit.sleeve)
	for foot: String in ["FootL", "FootR"]:
		for part in _meshes(who.part(foot)):
			part.material_override = look(suit.boot)
	if hero == "ice":
		var measured := WearBody._body(who.species, "neck")
		for side: float in [-1.0, 1.0]:
			var fold := measured.fold(side * PI / 2.0)
			var y := fold.y - 0.10 * measured.long
			var crystals := CityKit.make("x_shoulder")
			crystals.position = Vector3(side * measured.reach(side * PI / 2.0, y) * 0.98, y, 0)
			crystals.rotation.y = 0.0 if side > 0 else PI
			crystals.scale = Vector3.ONE * clampf(measured.neck, 0.8, 1.2) * 1.15
			body.add_child(crystals)


	elif hero == "bugs":
		_insects(who, body)
	elif hero == "wave":
		var measured := WearBody._body(who.species, "neck")
		var collar := CityKit.make("x_collar")
		var fold := measured.fold(0.0)
		collar.position = Vector3(0, fold.y - 0.01, 0)
		collar.scale = Vector3(measured.fold(PI / 2.0).x * 0.98, 0.28, (fold.x + measured.fold(PI).x) * 0.49)
		body.add_child(collar)


## Four shining wings on the back, a ladybird on one shoulder and a bee on the other.
static func _insects(who: Penguin, body: Node3D) -> void:
	var measured := WearBody._body(who.species, "neck")
	var size := clampf(measured.neck, 0.8, 1.2)
	var wings := CityKit.make("x_wings")
	var back := measured.fold(PI)
	var high := back.y - 0.16 * measured.long
	wings.position = Vector3(0, high, -measured.reach(PI, high) - 0.03)
	wings.scale = Vector3.ONE * size * 1.25
	for part in _meshes(wings):
		part.material_override = HeroBeetle.glass()
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	body.add_child(wings)
	for side: float in [-1.0, 1.0]:
		var fold := measured.fold(side * PI / 2.0)
		var y := fold.y - 0.06 * measured.long
		var bug := CityKit.make("x_ladybird" if side < 0.0 else "f_bee")
		bug.position = Vector3(side * measured.reach(side * PI / 2.0, y) * 0.96, y + (0.0 if side < 0.0 else 0.09), 0.05)
		bug.rotation = Vector3(0, side * 0.5, -side * 0.35)
		bug.scale = Vector3.ONE * size * (1.15 if side < 0.0 else 0.30)
		body.add_child(bug)


static func _glass() -> StandardMaterial3D:
	if _bubble == null:
		_bubble = StandardMaterial3D.new()
		_bubble.albedo_color = Color(0.62, 0.95, 1.0, 0.13)
		_bubble.emission_enabled = true
		_bubble.emission = Color("#5fd8ec")
		_bubble.emission_energy_multiplier = 0.2
		_bubble.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_bubble.roughness = 0.05
		_bubble.metallic_specular = 1.0
	return _bubble


static func _meshes(node: Node) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	if node is MeshInstance3D:
		out.append(node)
	for part: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		out.append(part)
	return out


## Only what is not glass.
static func _tint(part: MeshInstance3D, color: Color) -> void:
	for i in part.mesh.get_surface_count():
		var own := part.mesh.surface_get_material(i) as StandardMaterial3D
		if own and not "glass" in own.resource_name and not "glint" in own.resource_name and not "lens" in own.resource_name:
			part.set_surface_override_material(i, look(color if i == 0 else color.darkened(0.25)))


static func _cloth(hero: String) -> StandardMaterial3D:
	if not _looks.has(hero):
		var out := StandardMaterial3D.new()
		out.albedo_texture = load("res://assets/ui/suit_%s.png" % hero)
		out.roughness = 0.55
		out.emission_enabled = true
		out.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
		out.emission = Color.WHITE
		out.emission_texture = out.albedo_texture
		out.emission_energy_multiplier = GLOW
		_looks[hero] = out
	return _looks[hero]


static func _wrap(species: String) -> Mesh:
	if _wraps.has(species):
		return _wraps[species]
	var body := WearBody._body(species, "neck")
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in ROWS + 1:
		for i in ROUND + 1:
			var a := (float(i) / ROUND - 0.5) * TAU
			var fold := body.fold(a)
			var t := float(j) / ROWS
			var y := lerpf(fold.y - 0.005, body.low + 0.01, t)
			var far := maxf(body.reach(a, y), 0.05) + (0.06 if species in ["hero", "knight"] else 0.03)
			if j == 0:
				far = maxf(far, fold.x + 0.016)
			tool.set_uv(Vector2(float(i) / ROUND, t))
			tool.add_vertex(Vector3(sin(a) * far, y, cos(a) * far))
	var wide := ROUND + 1
	for j in ROWS:
		for i in ROUND:
			var n := j * wide + i
			for k: int in [n, n + 1, n + wide + 1, n, n + wide + 1, n + wide]:
				tool.add_index(k)
	tool.generate_normals()
	_wraps[species] = tool.commit()
	return _wraps[species]
