class_name FloeTeam
extends RefCounted
## What shows who belongs together in the small arenas (docs/references/floe_team.jpg): headbands, coloured rings on the snow, and the snowman that
## a penguin full of snow becomes.

static var _bands: Dictionary[String, Mesh] = {}
static var _looks: Dictionary[Color, StandardMaterial3D] = {}
static var _rings: Dictionary[Color, Mesh] = {}
static var _snowman: Mesh


static func _look(color: Color) -> StandardMaterial3D:
	if not _looks.has(color):
		var look := StandardMaterial3D.new()
		look.albedo_color = color
		look.roughness = 0.9
		look.cull_mode = BaseMaterial3D.CULL_DISABLED
		_looks[color] = look
	return _looks[color]


## A band round the head with two ends behind; every head has its own size.
static func band(who: Penguin, color: Color) -> void:
	var node := MeshInstance3D.new()
	node.name = "Band"
	node.mesh = _band(who.species)
	node.material_override = _look(color)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.rotation.x = -0.10  # higher at the front, over the eyes
	who.part("Head").add_child(node)


static func _band(species: String) -> Mesh:
	if _bands.has(species):
		return _bands[species]
	var shape: Dictionary = Penguin.SHAPES[species]
	var radius: float = shape["head"]
	var high := 0.19 * radius / WearHead.HEAD
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	const AROUND := 24
	const RIB: Array[Vector2] = [Vector2(-0.01, -0.052), Vector2(0.026, -0.040), Vector2(0.026, 0.040), Vector2(-0.01, 0.052)]  # out, up
	var at := func(i: int, k: int) -> Vector3:
		var a := i * TAU / AROUND
		var up := high + RIB[k].y * radius / WearHead.HEAD
		var out := WearHead._radius(up, radius, shape["head_full"]) + RIB[k].x + 0.006
		return Vector3(sin(a) * out, up, cos(a) * out * WearHead.DEPTH)
	for i in AROUND:
		for k in RIB.size() - 1:
			for one: Vector2i in [Vector2i(i, k), Vector2i(i + 1, k), Vector2i(i + 1, k + 1), Vector2i(i, k), Vector2i(i + 1, k + 1), Vector2i(i, k + 1)]:
				tool.set_smooth_group(k)
				tool.add_vertex(at.call(one.x, one.y))
	var back := -(WearHead._radius(high, radius, shape["head_full"]) * WearHead.DEPTH + 0.02)
	for side: float in [-1.0, 1.0]:  # a bow and two ends
		var points: Array[Vector3] = [Vector3(0, high + 0.03, back), Vector3(0, high - 0.03, back), Vector3(side * 0.16, high - 0.13, back - 0.12), Vector3(side * 0.20, high - 0.03, back - 0.12)]
		for k: int in [0, 1, 2, 0, 2, 3] if side > 0.0 else [0, 2, 1, 0, 3, 2]:
			tool.set_smooth_group(9)
			tool.add_vertex(points[k])
	tool.generate_normals()
	_bands[species] = tool.commit()
	return _bands[species]


## Lies on the snow round the feet.
static func ring(color: Color) -> Mesh:
	if not _rings.has(color):
		var points := PackedVector3Array()
		var index := PackedInt32Array()
		for i in 28:
			var way := Vector3(sin(i * TAU / 28), 0, cos(i * TAU / 28))
			points.append_array([way * 0.62, way * 0.80])
			var a := i * 2
			var b := (i + 1) % 28 * 2
			index.append_array([a, b, a + 1, b, b + 1, a + 1])
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = points
		arrays[Mesh.ARRAY_INDEX] = index
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var look := StandardMaterial3D.new()
		look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		look.cull_mode = BaseMaterial3D.CULL_DISABLED
		look.albedo_color = color
		mesh.surface_set_material(0, look)
		_rings[color] = mesh
	return _rings[color]


## Two balls of snow round the body; the face looks out over them. For a penguin 1.6 m high.
static func snowman() -> Mesh:
	if not _snowman:
		var mesh := ArrayMesh.new()
		for part in 2:
			var tool := SurfaceTool.new()
			var list: Array[Transform3D] = []
			var shape: PrimitiveMesh = SphereMesh.new()
			if part == 0:
				shape.radial_segments = 18
				shape.rings = 9
				list = [Transform3D(Basis.from_scale(Vector3(1.40, 1.05, 1.36)), Vector3(0, 0.42, 0)), Transform3D(Basis.from_scale(Vector3(0.98, 0.46, 0.96)), Vector3(0, 0.90, 0)),
					Transform3D(Basis.from_scale(Vector3(0.52, 0.22, 0.50)), Vector3(0, 1.60, -0.03))]
			else:
				shape.radial_segments = 8
				shape.rings = 4
				list = [Transform3D(Basis.from_scale(Vector3.ONE * 0.11), Vector3(0, 0.62, 0.66)), Transform3D(Basis.from_scale(Vector3.ONE * 0.11), Vector3(0, 0.40, 0.70))]
				for side: float in [-1.0, 1.0]:  # arms of twigs
					list.append(Transform3D(Basis(Vector3.BACK, side * 0.5) * Basis.from_scale(Vector3(0.62, 0.07, 0.07)), Vector3(side * 0.86, 0.80, 0.05)))
					list.append(Transform3D(Basis(Vector3.BACK, side * 1.3) * Basis.from_scale(Vector3(0.24, 0.055, 0.055)), Vector3(side * 1.02, 0.96, 0.05)))
			for one in list:
				tool.append_from(shape, 0, one)
			tool.set_material(_look(Color("#f6fbff") if part == 0 else Color("#6b4630")))
			tool.commit(mesh)
		_snowman = mesh
	return _snowman
