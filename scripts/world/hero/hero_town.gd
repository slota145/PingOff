class_name HeroTown
extends Node3D
## Draws the city of the heroes: houses and small things of every block are melted into one mesh each, the ground is painted by a shader.

const SUN := Vector3(0.50, 0.66, 0.56)
## How far the small things of a block are seen.
const NEAR := 145.0

var city: HeroCity
var sun: DirectionalLight3D
var air: Environment
var sky: MeshInstance3D
static var _arrays: Dictionary[String, Array] = {}


func build(from: HeroCity) -> void:
	city = from
	_light()
	_ground()
	_blocks()
	_fans()
	_clouds()


func _light() -> void:
	sun = DirectionalLight3D.new()
	sun.look_at_from_position(SUN, Vector3.ZERO)
	sun.light_color = Color("#fff0d6")
	sun.light_energy = 0.95
	sun.shadow_enabled = Game.shadows()
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 70.0
	sun.directional_shadow_fade_start = 0.75
	sun.shadow_bias = 0.06
	sun.shadow_normal_bias = 1.6
	add_child(sun)
	air = Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#cfe6f8")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#bcd3f6")
	air.ambient_light_energy = 0.62
	air.fog_enabled = true
	air.fog_mode = Environment.FOG_MODE_DEPTH
	air.fog_depth_begin = 120.0
	air.fog_depth_end = 1000.0
	air.fog_depth_curve = 1.1
	air.fog_light_color = Color("#cfe5fb")
	air.fog_density = 0.85
	air.fog_sky_affect = 0.0
	var world := WorldEnvironment.new()
	world.environment = air
	add_child(world)
	sky = MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 900.0
	ball.height = 1800.0
	ball.radial_segments = 24
	ball.rings = 12
	sky.mesh = ball
	sky.material_override = _shaded("hero_sky")
	(sky.material_override as ShaderMaterial).set_shader_parameter("sun", SUN)
	sky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sky.custom_aabb = AABB(Vector3.ONE * -1000.0, Vector3.ONE * 2000.0)
	add_child(sky)


static func _shaded(file: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/%s.gdshader" % file)
	return look


## The sky goes with the eye.
func follow(eye: Vector3) -> void:
	sky.position = eye


# --- the ground ---

func _ground() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var road := Color(1, 1, 1, 0.0)
	var slab := Color(1, 1, 1, 0.3)
	var half := HeroCity.EDGE
	for i in 6:
		for j in 6:
			var a := Vector2(-half + half / 3.0 * i, -half + half / 3.0 * j)
			_quad(tool, Vector3(a.x, 0, a.y), Vector3(a.x + half / 3.0, 0, a.y + half / 3.0), road)
	var k := HeroCity.KERB
	for i in range(-1, HeroCity.SIDE + 1):
		for j in range(-1, HeroCity.SIDE + 1):
			if HeroCity.letter(i, j) == "P":
				continue
			var at := HeroCity.middle(i, j)
			var low := (Vector2(at.x, at.z) - Vector2.ONE * HeroCity.SLAB).clampf(-half, half)
			var high := (Vector2(at.x, at.z) + Vector2.ONE * HeroCity.SLAB).clampf(-half, half)
			_slab(tool, low, high, k, slab)
	_slab(tool, Vector2(-50, -50), Vector2(50, 50), k, slab)
	# the wall by the water
	var wall := Color("#d7c8b0")
	for i in 20:
		var x := -half + half / 10.0 * i
		_wall(tool, Vector3(x, 0, half), Vector3(x + half / 10.0, 0, half), -5.0, 0.55, wall)
		_quad(tool, Vector3(x, 0.55, half - 0.7), Vector3(x + half / 10.0, 0.55, half), Color("#f4f8ff"))
		_wall(tool, Vector3(x + half / 10.0, 0, half - 0.7), Vector3(x, 0, half - 0.7), 0.0, 0.55, Color("#ebe0cc"))
	_put(tool.commit(), _shaded("hero_ground"), true)
	_put(_hills(), _shaded("hero_ground"), false)
	var sea := PlaneMesh.new()
	sea.size = Vector2(1300, 560)
	var node := _put(sea, _shaded("hero_sea"), false)
	node.position = Vector3(0, HeroCity.SEA, half + 279.0)


func _put(mesh: Mesh, look: Material, shade: bool) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shade else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return node


func _slab(tool: SurfaceTool, low: Vector2, high: Vector2, tall: float, color: Color) -> void:
	_quad(tool, Vector3(low.x, tall, low.y), Vector3(high.x, tall, high.y), color)
	var side := Color("#cfd3e2")
	_wall(tool, Vector3(low.x, 0, high.y), Vector3(high.x, 0, high.y), 0, tall, side)
	_wall(tool, Vector3(high.x, 0, high.y), Vector3(high.x, 0, low.y), 0, tall, side)
	_wall(tool, Vector3(high.x, 0, low.y), Vector3(low.x, 0, low.y), 0, tall, side)
	_wall(tool, Vector3(low.x, 0, low.y), Vector3(low.x, 0, high.y), 0, tall, side)


func _quad(tool: SurfaceTool, a: Vector3, b: Vector3, color: Color) -> void:
	for p: Vector3 in [a, Vector3(b.x, a.y, a.z), b, a, b, Vector3(a.x, a.y, b.z)]:
		tool.set_color(color)
		tool.set_normal(Vector3.UP)
		tool.add_vertex(p)


func _wall(tool: SurfaceTool, a: Vector3, b: Vector3, low: float, high: float, color: Color) -> void:
	var normal := (b - a).cross(Vector3.UP).normalized() * -1.0
	normal = Vector3(-(b - a).z, 0, (b - a).x).normalized()
	for p: Vector3 in [Vector3(a.x, low, a.z), Vector3(a.x, high, a.z), Vector3(b.x, high, b.z), Vector3(a.x, low, a.z), Vector3(b.x, high, b.z), Vector3(b.x, low, b.z)]:
		tool.set_color(color)
		tool.set_normal(normal)
		tool.add_vertex(p)


func _hills() -> Mesh:
	var half := HeroCity.EDGE
	var xs: Array[float] = []
	var zs: Array[float] = []
	for k in range(-16, 0):
		xs.append(-half + k * 24.0)
		zs.append(-half + k * 24.0)
	for k in 15:
		xs.append(-half + half * 2.0 / 14.0 * k)
		zs.append(-half + half * 2.0 / 14.0 * k)
	for k in range(1, 20):
		if k < 17:
			xs.append(half + k * 24.0)
		zs.append(half + k * 24.0)
	var wide := xs.size()
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for z in zs:
		for x in xs:
			var on_edge := absf(x) <= half + 0.1 and z <= half + 0.1 and z >= -half - 0.1
			var y := 0.1 if on_edge else HeroCity.land(x, z)
			var rise := HeroCity.land(x + 3.0, z) - HeroCity.land(x - 3.0, z)
			var run := HeroCity.land(x, z + 3.0) - HeroCity.land(x, z - 3.0)
			var normal := Vector3(-rise, 6.0, -run).normalized()
			if on_edge:
				normal = Vector3.UP
			var steep := clampf((1.0 - normal.y) * 2.6, 0.0, 1.0)
			var color := Color("#f3f8ff").lerp(Color("#9db4d6"), steep).lerp(Color("#dfe9fb"), clampf(y / 160.0, 0.0, 0.6))
			if y < HeroCity.SEA + 1.5:
				color = Color("#bfe3ee")
			tool.set_color(color)
			tool.set_normal(normal)
			tool.add_vertex(Vector3(x, y, z))
	for j in zs.size() - 1:
		for i in wide - 1:
			if absf((xs[i] + xs[i + 1]) / 2.0) < half and absf((zs[j] + zs[j + 1]) / 2.0) < half:
				continue
			var a := j * wide + i
			for n: int in [a, a + 1, a + wide + 1, a, a + wide + 1, a + wide]:
				tool.add_index(n)
	return tool.commit()


# --- houses and things ---

## The triangles of a model (without parts that move): arrays for every kind of paint.
static func _parts(id: String) -> Array:
	if not _arrays.has(id):
		var out := []
		var model := CityKit.make(id)
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D"):
			if str(part.name).begins_with("Spin"):
				continue
			for i in part.mesh.get_surface_count():
				var arrays := part.mesh.surface_get_arrays(i)
				var look := part.mesh.surface_get_material(i)
				var glow := look is StandardMaterial3D and (look as StandardMaterial3D).resource_name == "paint_glow"
				var color: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
				if glow:  # a glowing thing: alpha 0.3 in the shader of the houses
					for k in color.size():
						color[k].a = 0.3
				out.append([part.transform * (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array), Transform3D(part.transform.basis, Vector3.ZERO) * (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array),
						color, arrays[Mesh.ARRAY_TEX_UV], arrays[Mesh.ARRAY_INDEX]])
		model.free()
		_arrays[id] = out
	return _arrays[id]


## Many models in one mesh: [[id, place], ...], round the point middle.
static func melt(what: Array, middle: Vector3) -> ArrayMesh:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var uvs := PackedVector2Array()
	var index := PackedInt32Array()
	for one: Array in what:
		var place: Transform3D = one[1]
		place.origin -= middle
		for part: Array in _parts(one[0]):
			var from := points.size()
			points.append_array(place * (part[0] as PackedVector3Array))
			normals.append_array(Transform3D(place.basis.orthonormalized(), Vector3.ZERO) * (part[1] as PackedVector3Array))
			colors.append_array(part[2])
			uvs.append_array(part[3])
			var own: PackedInt32Array = part[4]
			var to := index.size()
			index.append_array(own)
			for k in range(to, index.size()):
				index[k] += from
	var mesh := ArrayMesh.new()
	if points.is_empty():
		return mesh
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = index
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, CityKit.paint())
	return mesh


func _blocks() -> void:
	var houses: Dictionary[int, Array] = {}
	var small: Dictionary[int, Array] = {}
	for one in city.houses:
		if not houses.has(one.block):
			houses[one.block] = []
		houses[one.block].append([one.id, Transform3D(Basis(Vector3.UP, one.turn * PI / 2.0), one.at)])
	for one in city.props:
		var place := Transform3D(Basis(Vector3.UP, one.turn).scaled(Vector3.ONE * float(one.size)), one.at)
		if one.id in ["bridge", "lighthouse"]:
			_mesh([[one.id, place]], one.at, 0.0)
			continue
		if not small.has(one.block):
			small[one.block] = []
		small[one.block].append([one.id, place])
	for block in houses:
		_mesh(houses[block], HeroCity.middle(block % HeroCity.SIDE, block / HeroCity.SIDE), 0.0)
	for block in small:
		var middle := HeroCity.middle(block % HeroCity.SIDE, block / HeroCity.SIDE)
		if block >= 100:
			middle = (small[block][0][1] as Transform3D).origin
		_mesh(small[block], middle, NEAR if block < 100 and not block in [44, 45, 54, 55] else NEAR * 1.9)


func _mesh(what: Array, middle: Vector3, far: float) -> void:
	var node := MeshInstance3D.new()
	node.mesh = melt(what, middle)
	node.position = middle
	if far > 0.0:
		node.visibility_range_end = far
	add_child(node)


func _fans() -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = CityKit.mesh("fan", "Spin").duplicate()
	many.mesh.surface_set_material(0, _shaded("hero_spin"))
	many.instance_count = city.fans.size()
	for i in city.fans.size():
		many.set_instance_transform(i, Transform3D(Basis.IDENTITY, city.fans[i]))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## Soft clouds to fly through.
func _clouds() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 10
	ball.rings = 4
	for one: Array in [[Vector3(0, 0, 0), 7.0], [Vector3(8, -1, 1), 5.0], [Vector3(-8, -1.5, 0), 5.2], [Vector3(3, 1.5, -4), 5.0], [Vector3(-3.5, 0.5, 4), 4.6], [Vector3(13, -2, 0), 3.2], [Vector3(-13, -2.4, 1), 3.0]]:
		tool.append_from(ball, 0, Transform3D(Basis.from_scale(Vector3(one[1], float(one[1]) * 0.62, one[1])), one[0]))
	var mesh := tool.commit()
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#ffffff")
	look.emission_enabled = true
	look.emission = Color("#dbe4f4")
	look.emission_energy_multiplier = 0.62
	mesh.surface_set_material(0, look)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = mesh
	many.instance_count = 20
	var luck := RandomNumberGenerator.new()
	luck.seed = 4
	for i in 20:
		var at := Vector3(luck.randf_range(-420, 420), luck.randf_range(128, 190), luck.randf_range(-420, 470))
		many.set_instance_transform(i, Transform3D(Basis(Vector3.UP, luck.randf() * TAU).scaled(Vector3.ONE * luck.randf_range(0.9, 2.1)), at))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
