class_name FloeScenery
extends Node3D
## Everything that stands on the island, drawn in one go for each kind and part of the island (MultiMesh): few calls for the phone. Models:
## assets/models/floe/<kind>.glb with one mesh; without one a plain block of the size in FloeLayout.KINDS is shown.

const FILE := "res://assets/models/floe/%s.glb"
const TINTS: Array[Color] = [Color("#ff6b5e"), Color("#4da3ff"), Color("#ffc83d"), Color("#5fcf6c"), Color("#ff9a3d"), Color("#b07bff")]

const TEAMS: Array[Color] = [Color("#3f8df2"), Color("#ff8a2a")]

static var _meshes: Dictionary[String, Mesh] = {}

## For every thing: [MultiMesh, number in it].
var _where: Array[Array] = []
var _things: Array[Dictionary] = []
## The things on every piece of ice, and the pieces that go down now.
var _on: Dictionary[int, PackedInt32Array] = {}
var _sinks: Array[int] = []
var _cable: MeshInstance3D


static func mesh(kind: String) -> Mesh:
	if _meshes.has(kind):
		return _meshes[kind]
	var found: Mesh
	if ResourceLoader.exists(FILE % kind):
		var scene: Node = (load(FILE % kind) as PackedScene).instantiate()
		for node: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			found = node.mesh
			break
		scene.free()
		for i in found.get_surface_count():
			if not found.surface_get_name(i).begins_with("Glass"):
				found.surface_set_material(i, _paint())
	elif FloeDye.DYES.has(kind):
		found = FloeDye.mesh(kind)
	else:
		found = _block(kind)
	_meshes[kind] = found
	return found


static var _look: ShaderMaterial


static func _paint() -> ShaderMaterial:
	if not _look:
		_look = ShaderMaterial.new()
		_look.shader = load("res://assets/shaders/floe_paint.gdshader")
	return _look


static func _block(kind: String) -> Mesh:
	var tool := SurfaceTool.new()
	for part: Array in FloeLayout.about(kind).parts:
		var shape: PrimitiveMesh
		if part.size() == 5:
			shape = CylinderMesh.new()
			shape.top_radius = part[2] * 0.7
			shape.bottom_radius = part[2]
			shape.height = part[4] - part[3]
			shape.radial_segments = 10
			shape.rings = 0
		else:
			shape = BoxMesh.new()
			shape.size = Vector3(part[2] * 2, part[5] - part[4], part[3] * 2)
			if part.size() > 6:
				var slope := Transform3D(Basis(Vector3(1, part[6], 0), Vector3.UP, Vector3.BACK), Vector3(part[0], part[5] - 0.2, part[1]))
				shape.size.y = 0.4
				tool.append_from(shape, 0, slope)
				continue
		tool.append_from(shape, 0, Transform3D(Basis(), Vector3(part[0], (part[-1] + part[-2]) / 2.0, part[1])))
	var look := StandardMaterial3D.new()
	look.albedo_color = Color.from_hsv(fmod(kind.hash() * 0.0001, 1.0), 0.4, 0.9)
	tool.set_material(look)
	return tool.commit()


func build(things: Array[Dictionary]) -> void:
	_things = things
	_where.resize(things.size())
	for i in things.size():
		var cell := FloeLand.cell_index(things[i].at)
		if not _on.has(cell):
			_on[cell] = PackedInt32Array()
		_on[cell].append(i)
	var groups: Dictionary[String, PackedInt32Array] = {}
	for i in things.size():
		var at: Vector2 = things[i].at
		var key := "%s %d %d" % [things[i].kind, int((at.x + 124.0) / 62.0), int((at.y + 72.0) / 72.0)]
		if not groups.has(key):
			groups[key] = PackedInt32Array()
		groups[key].append(i)
	for key in groups:
		var kind := key.get_slice(" ", 0)
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_colors = true  # without it everything is black on phones without Vulkan
		many.use_custom_data = true
		many.mesh = mesh(kind)
		many.instance_count = groups[key].size()
		for k in groups[key].size():
			var i := groups[key][k]
			_where[i] = [many, k]
			many.set_instance_transform(k, _place(things[i], 0.0))
			many.set_instance_color(k, Color.WHITE)
			many.set_instance_custom_data(k, tint(things[i], i).srgb_to_linear() if things[i].has("team") or kind in ["container", "gumdrop", "lollipop"] else Color.WHITE)
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		var tall := many.mesh.get_aabb().end.y
		if not things[groups[key][0]].has("team") and tall < 6.4:  # small things are not seen from the other end of the island
			node.visibility_range_end = 90.0 if tall < 4.0 else 125.0
		if FloeLayout.about(kind).get("thin", false):
			node.visibility_range_end = 75.0
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)


## What nobody touches: the ropes of the cable car and ice in the sea all round. Only what has its model.
func build_far(arena := false) -> void:
	if not arena and ResourceLoader.exists(FILE % "cable"):
		_cable = MeshInstance3D.new()
		_cable.mesh = mesh("cable")
		_cable.name = "Cable"
		add_child(_cable)
	var random := RandomNumberGenerator.new()
	random.seed = 11
	for kind: String in ["iceberg_0", "iceberg_1", "iceberg_2", "floe_0", "floe_1"]:
		if not ResourceLoader.exists(FILE % kind):
			continue
		var small := kind.begins_with("floe")
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_colors = true  # without it everything is black on phones without Vulkan
		many.use_custom_data = true
		many.mesh = mesh(kind)
		many.instance_count = 16 if small else 7
		for i in many.instance_count:
			var way := Vector2.from_angle((i + random.randf_range(0.1, 0.9)) * TAU / many.instance_count)
			# outside of the ground one can swim in
			var at := way * (0.72 if arena else 1.0) * (minf((94.0 if arena else 130.0) / maxf(absf(way.x), 0.01), (70.0 if arena else 80.0) / maxf(absf(way.y), 0.01)) + (random.randf_range(0, 25) if small else random.randf_range(12, 70)))
			many.set_instance_transform(i, Transform3D(Basis(Vector3.UP, random.randf() * TAU) * Basis.from_scale(Vector3.ONE * random.randf_range(0.8, 1.5)), Vector3(at.x, 0, at.y)))
			many.set_instance_color(i, Color.WHITE)
			many.set_instance_custom_data(i, Color.WHITE)
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)


## Blue for the half of the first team, orange for the other one.
static func tint(thing: Dictionary, i: int) -> Color:
	return TEAMS[int(thing.team)] if thing.has("team") and thing.kind != "jelly_cube" else TINTS[i % TINTS.size()]


static func _place(thing: Dictionary, sunk: float) -> Transform3D:
	var base: float = thing.base
	return Transform3D(Basis(Vector3.UP, thing.turn) * Basis(Vector3.BACK, sunk * 0.35 * sin(float(thing.at.x))) * Basis.from_scale(Vector3.ONE * float(thing.size)),
		Vector3(thing.at.x, base - 0.04 - (maxf(base, 0.0) + 12.0) * sunk, thing.at.y))


## Goes down with the ice under it.
func sink(land: FloeLand, cells: Array[int]) -> void:
	for cell in cells:
		if not cell in _sinks:
			_sinks.append(cell)
	if _sinks.is_empty():
		return
	if _cable:
		for foot: Vector2 in FloeLayout.CABLE:
			_cable.position.y = minf(_cable.position.y, -30.0 * land.sunk[FloeLand.cell_index(foot)])
		_cable.visible = _cable.position.y > -29.0
	for cell: int in _sinks.duplicate():
		for i in _on.get(cell, PackedInt32Array()):
			(_where[i][0] as MultiMesh).set_instance_transform(_where[i][1], _place(_things[i], land.sunk[cell]))
		if land.sunk[cell] >= 1.0:  # shown for the last time
			_sinks.erase(cell)
