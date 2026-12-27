class_name FloeGround
extends Node3D
## The picture of the ground: a few big pieces for the whole island (cheap for the phone), painted with vertex colours. The shader sinks the cells.

const CHUNK := Vector2i(6, 5)
const SIDE := 3.2
const SNOW := {"mountain": Color("#eef5fc"), "town": Color("#f3f7fb"), "forest": Color("#eaf4f3"), "candy": Color("#ffd3e4"), "pirate": Color("#f1f5f6"), "crystal": Color("#e6eefd"),
	"harbor": Color("#e6ebf0")}

var material := ShaderMaterial.new()
var _land: FloeLand
var _cells := Image.create(FloeLand.CELLS.x, FloeLand.CELLS.y, false, Image.FORMAT_RG8)
var _texture: ImageTexture


func build(land: FloeLand) -> void:
	_land = land
	_texture = ImageTexture.create_from_image(_cells)
	material.shader = load("res://assets/shaders/floe_ground.gdshader")
	material.set_shader_parameter("cells", _texture)
	var quads: Dictionary[Vector2i, Array] = {}
	for y in FloeLand.LONG - 1:
		for x in FloeLand.WIDE - 1:
			var i := y * FloeLand.WIDE + x
			var h := land.data.heights
			if maxf(maxf(h[i], h[i + 1]), maxf(h[i + FloeLand.WIDE], h[i + FloeLand.WIDE + 1])) < -0.9:
				continue
			var key := Vector2i(x * CHUNK.x / FloeLand.WIDE, y * CHUNK.y / FloeLand.LONG)
			if not quads.has(key):
				quads[key] = []
			quads[key].append(Vector2i(x, y))
	for key in quads:
		_chunk(quads[key])


func _cell(x: int, y: int) -> Vector2i:
	return FloeLand.cell_of(FloeLand.FROM + Vector2(x + 0.5, y + 0.5))


func _chunk(quads: Array) -> void:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var cells := PackedVector2Array()
	var index := PackedInt32Array()
	var known: Dictionary[Vector4i, int] = {}
	for quad: Vector2i in quads:
		var cell := _cell(quad.x, quad.y)
		var four := PackedInt32Array()
		for step: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
			var at := quad + step
			var key := Vector4i(at.x, at.y, cell.x, cell.y)
			if not known.has(key):
				known[key] = points.size()
				points.append(_point(at))
				normals.append(_normal(at))
				colors.append(_color(at))
				cells.append(Vector2(cell))
			four.append(known[key])
		# the shorter diagonal makes nicer hills
		if absf(points[four[0]].y - points[four[2]].y) < absf(points[four[1]].y - points[four[3]].y):
			index.append_array([four[0], four[1], four[2], four[0], four[2], four[3]])
		else:
			index.append_array([four[0], four[1], four[3], four[1], four[2], four[3]])
		# blue sides where another piece of ice begins
		var sides: Array[Array] = [[Vector2i(0, -1), 0, 1], [Vector2i(1, 0), 1, 2], [Vector2i(0, 1), 2, 3], [Vector2i(-1, 0), 3, 0]]
		for side in sides:
			var next: Vector2i = quad + (side[0] as Vector2i)
			if _cell(next.x, next.y) == cell:
				continue
			var a := points[four[side[1]]]
			var b := points[four[side[2]]]
			if maxf(a.y, b.y) < -0.5:
				continue
			var from := points.size()
			var out_ := Vector3(side[0].x, 0, side[0].y)
			for p: Vector3 in [a, b, b - Vector3(0, SIDE, 0), a - Vector3(0, SIDE, 0)]:
				points.append(p)
				normals.append(out_)
				cells.append(Vector2(cell))
			colors.append_array([Color("#a9e2f7", 0.0), Color("#a9e2f7", 0.0), Color("#3f9fd0", 0.0), Color("#3f9fd0", 0.0)])
			index.append_array([from, from + 2, from + 1, from, from + 3, from + 2])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV2] = cells
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = material
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


func _high(at: Vector2i) -> float:
	return _land.data.heights[clampi(at.y, 0, FloeLand.LONG - 1) * FloeLand.WIDE + clampi(at.x, 0, FloeLand.WIDE - 1)]


func _point(at: Vector2i) -> Vector3:
	return Vector3(FloeLand.FROM.x + at.x, _high(at), FloeLand.FROM.y + at.y)


func _normal(at: Vector2i) -> Vector3:
	return Vector3(_high(at - Vector2i(1, 0)) - _high(at + Vector2i(1, 0)), 2.0, _high(at - Vector2i(0, 1)) - _high(at + Vector2i(0, 1))).normalized()


func _color(at: Vector2i) -> Color:
	var i := clampi(at.y, 0, FloeLand.LONG - 1) * FloeLand.WIDE + clampi(at.x, 0, FloeLand.WIDE - 1)
	var p := FloeLand.FROM + Vector2(at)
	var high := _land.data.heights[i]
	var zone: String = FloeLand.PLACES.keys()[_land.data.zones[i]]
	var c: Color = SNOW[zone]
	if zone == "candy":  # vanilla and mint between the pink
		var wave := sin(p.x * 0.33 + sin(p.y * 0.21) * 1.8) * sin(p.y * 0.29 + 0.6)
		c = c.lerp(Color("#fff0b8") if wave > 0.0 else Color("#c9f5e6"), smoothstep(0.30, 0.55, absf(wave)))
	match _land.data.grounds[i]:
		FloeLand.Ground.ICE:
			c = Color("#8fdcf5").lerp(Color("#c4f1fc"), 0.5 + 0.5 * sin(p.x * 0.8 + p.y * 0.5))
		FloeLand.Ground.SAND:
			c = Color("#f3dda2")
	if zone == "harbor" and p.distance_to(Vector2(55, 5)) < 11.0:
		c = Color("#b9c2cc")
	var up := _normal(at).y
	var rock := smoothstep(0.80, 0.66, up)
	c = c.lerp((Color("#d99a63") if zone == "candy" else Color("#7d8794")).lerp(Color("#a9b2bd"), 0.5 + 0.5 * sin(high * 2.3 + p.x)), rock)
	if high < 0.5 and rock > 0.2:
		c = c.lerp(Color("#9adcf4"), smoothstep(0.6, -0.2, high))
	# soft shade in hollows
	var hollow := _high(at + Vector2i(2, 0)) + _high(at - Vector2i(2, 0)) + _high(at + Vector2i(0, 2)) + _high(at - Vector2i(0, 2)) - 4.0 * high
	c = c.darkened(clampf(hollow * 0.045, 0.0, 0.16))
	return Color(c, 1.0)


## Shows which cells shake and sink; the ring is the ice that stays.
func show_ice(game: FloeRound) -> void:
	for i in game._until:
		var sunk := _land.sunk[i]
		_cells.set_pixel(i % FloeLand.CELLS.x, i / FloeLand.CELLS.x, Color(sunk, game.trembles(i) if sunk <= 0.0 else 0.0, 0))
	_texture.update(_cells)
