class_name FloeGround
extends Node3D
## The picture of the ground: a few big pieces for the whole island (cheap for the phone), painted with vertex colours. The shader sinks the cells.

const CHUNK := Vector2i(8, 5)
const SIDE := 3.2
const SNOW := {"mountain": Color("#eef5fc"), "town": Color("#f3f7fb"), "forest": Color("#eaf4f3"), "candy": Color("#ffd3e4"), "pirate": Color("#f1f5f6"), "crystal": Color("#e6eefd"),
	"harbor": Color("#e6ebf0"), "park": Color("#ffe3ec"), "volcano": Color("#f1ece8"), "space": Color("#e9f1fa")}

## The floor of the blue and of the orange base.
const BASES: Dictionary[String, Array] = {"castle": [Color("#a9ccff"), Color("#ffcba0")], "port": [Color("#dcb888"), Color("#e8b880")], "candy": [Color("#f4bdf0"), Color("#ffbcc0")]}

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
	if land.map == "candy":
		_chocolate()


## The river of the candy factory: a smooth brown surface a little over the sea.
func _chocolate() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wide := Vector2i(FloeArena.EDGE)
	for x in range(-wide.x, wide.x):
		for y in range(-wide.y, wide.y):
			var p := Vector2(x, y)
			if FloeArena.inside(p + Vector2(0.5, 0.5)) < 0.4 or minf(minf(_land.snow(p), _land.snow(p + Vector2.ONE)), minf(_land.snow(p + Vector2.RIGHT), _land.snow(p + Vector2.DOWN))) > 0.1:
				continue
			for step: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				var at := p + step
				tool.set_normal(Vector3(0.10 * sin(at.y * 1.1 + at.x * 0.4), 1.0, 0.10 * sin(at.x * 0.9)).normalized())
				tool.set_color(Color("#7a4424").lerp(Color("#9a5c34"), 0.5 + 0.5 * sin(at.x * 0.7 + sin(at.y * 0.6) * 2.0)))
				tool.add_vertex(Vector3(at.x, 0.05, at.y))
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.roughness = 0.3
	tool.set_material(look)
	var node := MeshInstance3D.new()
	node.name = "Chocolate"
	node.mesh = tool.commit()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## Snow, sand or vanilla; the bases a little in the colour of their team.
func _arena_color(p: Vector2) -> Color:
	var wave := sin(p.x * 0.33 + sin(p.y * 0.21) * 1.8) * sin(p.y * 0.29 + 0.6)
	var c := Color("#eef5fc")
	match _land.map:
		"boss":  # a wide trodden way round the lake
			return c.lerp(Color("#d3e6f5"), smoothstep(1.5, 0.4, absf(p.length() - 15.6 - 0.8 * sin(p.angle() * 5.0))))
		"castle":  # paths of ice from the pond to the gates and the bases
			c = c.lerp(Color("#b4ddf5"), smoothstep(2.2, 1.0, minf(absf(p.x + sin(p.y * 0.5)), absf(p.y + sin(p.x * 0.4)))))
		"port":
			c = Color("#f7dd9c").lerp(Color("#ecc67e"), smoothstep(0.1, 0.7, wave))
		"candy":
			c = Color("#ffe5a8").lerp(Color("#ffd0dc"), smoothstep(0.1, 0.7, wave))
	c = c.lerp(BASES[_land.map][0 if p.x < 0.0 else 1], smoothstep(20.5, 22.0, absf(p.x)))
	if _land.map != "castle":  # full colours; snow stays as bright as on the island
		c = c.srgb_to_linear()
	if FloeArena.inside(p) < 3.0 and _land.map != "castle":  # snow lies along the edge
		c = c.lerp(Color("#f4f9fd"), smoothstep(3.0, 1.8, FloeArena.inside(p) + 0.5 * sin(p.x * 1.3 + p.y)))
	return c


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
		FloeLand.Ground.WARM:
			c = Color("#c08a62").lerp(Color("#dba878"), 0.5 + 0.5 * sin(p.x * 0.45 + 2.0 * sin(p.y * 0.3))).srgb_to_linear()
	if _land.map:
		c = _arena_color(p)
	if not _land.map and zone == "harbor" and p.distance_to(Vector2(55, 5)) < 11.0:
		c = Color("#b9c2cc")
	var up := _normal(at).y
	if zone == "park":  # a sweeter path from the gate past everything
		c = c.lerp(Color("#ffe9a8").srgb_to_linear(), smoothstep(3.4, 2.4, absf(p.y + 9.0 + 5.0 * sin(p.x * 0.16))))
	elif zone == "space" and not _land.map:  # swept grey ways
		var way := minf(absf(p.y + 39.0 + 2.0 * sin(p.x * 0.2)), absf(p.x - 90.0) if p.y < -39.0 else 99.0)
		c = c.lerp(Color("#b4c0ce").srgb_to_linear(), smoothstep(2.6, 1.8, way))
	var hot := p.distance_to(FloeShape.VOLCANO)
	var peak := smoothstep(FloeShape.VOLCANO_WIDE + 0.6, FloeShape.VOLCANO_WIDE - 0.8, hot) if not _land.map else 0.0
	if peak > 0.0:  # brown rocks and three streams of lava
		var turn := (p - FloeShape.VOLCANO).angle()
		var stone := Color("#7c5140").lerp(Color("#a0704f"), 0.5 + 0.5 * sin(turn * 11.0 + hot * 0.9)).srgb_to_linear()
		var lava := absf(angle_difference(0.0, fposmod(turn * 3.0 + 0.45 * sin(hot * 0.9), TAU))) / 3.0 * hot  # metres from the nearest stream
		stone = stone.lerp(Color("#ff7a1c").srgb_to_linear().lerp(Color("#ffd23c").srgb_to_linear(), smoothstep(0.7, 0.0, lava)), smoothstep(1.7, 0.9, lava) * smoothstep(12.5, 10.5, hot))
		c = c.lerp(stone, peak)
	var rock := smoothstep(0.80, 0.66, up)
	c = c.lerp((Color("#d99a63") if zone == "candy" or _land.map == "candy" else Color("#c9a266") if _land.map == "port" else Color("#8a6250") if zone == "volcano" else Color("#7d8794")).lerp(Color("#a9b2bd"), 0.5 + 0.5 * sin(high * 2.3 + p.x)), rock * (1.0 - peak))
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
