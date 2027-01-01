class_name SeaWondersView
extends Node3D
## What the surprises of the sea look like (sea_wonders.gd): a pod of dolphins and their rings of bubbles, the rainbow that is a road, coins round the whirlpool
## (its hole and its foam are in sea_water.gdshader) and the water that shoots out of it.

const POD := 5
const RING := 6.2

var wonders: SeaWonders
var world: SeaWorld
var _pod: Array[Node3D] = []
var _under: Array[bool] = []
var _rings: Array[Node3D] = []
var _road: Node3D
var _bow: ShaderMaterial
var _gold: Array[Node3D] = []
var _jet: MeshInstance3D
var _time := 0.0
var _jets := 9.0
var _jet_at := Vector2.ZERO
## Seconds since the dolphins jump all together.
var _leap := 99.0


func set_up(rules: SeaWonders, sea: SeaWorld) -> void:
	wonders = rules
	world = sea
	for i in POD:
		var one := SeaKit.light("dolphin")
		add_child(one)
		one.scale = Vector3.ONE * (2.0 if i == 0 else 1.65)
		one.hide()
		_pod.append(one)
		_under.append(true)
	for i in 2:
		_rings.append(_ring())
	_road = Node3D.new()
	add_child(_road)
	_road.hide()
	_bow = ShaderMaterial.new()
	_bow.shader = load("res://assets/shaders/bow.gdshader")
	_bow.set_shader_parameter("strength", 0.95)
	var band := MeshInstance3D.new()
	band.mesh = _arch()
	band.material_override = _bow
	band.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_road.add_child(band)
	var clouds := MeshInstance3D.new()
	clouds.mesh = _clouds()
	var white := StandardMaterial3D.new()
	white.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	white.vertex_color_use_as_albedo = true
	white.vertex_color_is_srgb = true
	clouds.material_override = white
	clouds.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_road.add_child(clouds)
	for i in SeaWonders.GOLD:
		var coin := MeshInstance3D.new()
		coin.mesh = SlideTheme.common()["Coin"]
		coin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		coin.scale = Vector3.ONE * 2.4
		coin.hide()
		add_child(coin)
		_gold.append(coin)
	_jet = MeshInstance3D.new()
	_jet.mesh = _column()
	_jet.material_override = white
	_jet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_jet.hide()
	add_child(_jet)


## The road of the rainbow: along +z, its middle line as SeaWonders.road().
static func _arch() -> ArrayMesh:
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	var order := PackedInt32Array()
	var n := 48
	for i in n + 1:
		var t := float(i) / n
		var far := lerpf(-4.0, SeaWonders.LONG + 4.0, t)
		var high := SeaWonders.road(far) if far >= 0.0 and far <= SeaWonders.LONG else -2.6
		for side in 2:
			points.append(Vector3((side * 2.0 - 1.0) * SeaWonders.WIDE * 0.5, high, far))
			uvs.append(Vector2(t, side))
		if i > 0:
			var a := i * 2 - 2
			order.append_array([a, a + 2, a + 1, a + 1, a + 2, a + 3])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## Soft clouds on both sides of both feet.
static func _clouds() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 14
	ball.rings = 7
	var parts := ball.get_mesh_arrays()
	var points: PackedVector3Array = parts[Mesh.ARRAY_VERTEX]
	var order: PackedInt32Array = parts[Mesh.ARRAY_INDEX]
	for end: float in [0.0, SeaWonders.LONG]:
		for side: float in [-1.0, 1.0]:
			for one: Array in [[0.0, 0.2, 0.0, 3.0], [2.6, -0.3, 1.0, 2.2], [0.3, -0.4, 3.2, 2.3], [-0.2, -0.5, -3.0, 2.1], [1.2, 1.7, 0.4, 1.9]]:
				for i in order:
					var p := points[i]
					tool.set_color(Color("#cfe6f7").lerp(Color.WHITE, smoothstep(-0.7, 0.35, p.y)))
					tool.add_vertex(Vector3(side * (SeaWonders.WIDE * 0.5 + 1.6 + float(one[0])), one[1], end + float(one[2])) + p * float(one[3]))
	return tool.commit()


## Water that stands up like a tree.
static func _column() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows: Array = [[0.0, 5.2], [0.08, 3.6], [0.2, 2.6], [0.45, 2.0], [0.68, 2.1], [0.80, 2.8], [0.88, 3.5], [0.94, 3.4], [0.98, 2.2], [1.0, 0.1]]
	var n := 24
	for k in rows.size() - 1:
		for i in n:
			for one: Array in [[k, i], [k, i + 1], [k + 1, i], [k, i + 1], [k + 1, i + 1], [k + 1, i]]:
				var a := int(one[1]) * TAU / n
				var row: Array = rows[one[0]]
				var lobe := 1.0 + 0.16 * sin(a * 6.0 + int(one[0]) * 1.1)
				tool.set_color(Color("#8fdcf2").lerp(Color.WHITE, clampf(0.55 + 0.5 * sin(a * 6.0 + int(one[0]) * 1.1) + 0.4 * absf(float(row[0]) - 0.5), 0.0, 1.0)))
				tool.add_vertex(Vector3(cos(a) * float(row[1]) * lobe, row[0], sin(a) * float(row[1]) * lobe))
	return tool.commit()


func _ring() -> Node3D:
	var node := Node3D.new()
	var band := MeshInstance3D.new()
	var torus := TorusMesh.new()
	torus.inner_radius = RING - 0.5
	torus.outer_radius = RING + 0.5
	torus.rings = 40
	torus.ring_segments = 10
	band.mesh = torus
	band.rotation.x = PI / 2
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	band.material_override = look
	band.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(band)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = Puff.ball(Color("#f2feff"), 0.5)
	many.instance_count = 16
	for i in 16:
		many.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * (0.75 + 0.5 * (i % 3) * 0.6)), Vector3(cos(i * TAU / 16), sin(i * TAU / 16), 0) * (RING + 0.1 * (i % 2))))
	var bubbles := MultiMeshInstance3D.new()
	bubbles.multimesh = many
	bubbles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(bubbles)
	node.hide()
	add_child(node)
	return node


func leap() -> void:
	_leap = 0.0


func shoot(at: Vector2) -> void:
	_jets = 0.0
	_jet_at = at


func pose(delta: float, me: SeaShip, near: bool) -> void:
	_time += delta
	_leap += delta
	_jets += delta
	visible = near
	if not near:
		return
	var state := wonders.state
	var kind := wonders.kind
	_swim(me, kind == "dolphins" and state != "away")
	for i in 2:
		var on := i < wonders.hoops.size()
		_rings[i].visible = on
		if on:
			var hoop := wonders.hoops[i]
			var at: Vector2 = hoop.at
			_rings[i].position = Vector3(at.x, SeaWaves.height(at, world.clock) + 1.8 + me.lift, at.y)
			_rings[i].rotation = Vector3(0, hoop.yaw, 0.0)
			_rings[i].rotate_object_local(Vector3.BACK, _time * 0.8)
			_rings[i].scale = Vector3.ONE * ((1.0 + 0.05 * sin(_time * 6.0)) if i == 0 else 0.8)
			((_rings[i].get_child(0) as MeshInstance3D).material_override as StandardMaterial3D).albedo_color = Color("#ffd23c") if i == 0 else Color("#5fd6f5")
	var bridge := kind == "rainbow" and state != "away"
	_road.visible = bridge
	if bridge:
		_road.position = Vector3(wonders.at.x, 0.0, wonders.at.y)
		_road.rotation.y = atan2(wonders.way.x, wonders.way.y)
		_bow.set_shader_parameter("drawn", clampf(wonders.time * 0.55, 0.0, 1.1) if state == "there" else 1.1)
		_bow.set_shader_parameter("strength", 0.95 * (1.0 - smoothstep(1.5, 3.3, wonders.time)) if state == "end" else 0.95)
		_road.get_child(1).scale = Vector3.ONE if state != "end" else Vector3(1, maxf(0.02, 1.0 - smoothstep(2.0, 3.4, wonders.time)), 1)
	_show_gold(state)
	_jet.visible = _jets < 1.5
	if _jet.visible:
		_jet.position = Vector3(_jet_at.x, -6.0, _jet_at.y)
		var k := sin(minf(1.0, _jets / 1.5) * PI)
		_jet.scale = Vector3(0.7 + 0.5 * k, maxf(0.05, 30.0 * pow(k, 0.7)), 0.7 + 0.5 * k)
		_jet.rotation.y = _time * 7.0


func _show_gold(state: String) -> void:
	var on := wonders.kind in ["rainbow", "whirl"] and state in ["there", "ride"] and wonders.time > (1.6 if state == "there" else -1.0)
	for i in _gold.size():
		var coin := _gold[i]
		coin.visible = on and i >= wonders.taken
		if not coin.visible:
			continue
		if wonders.kind == "rainbow":
			var far := SeaWonders.gold_at(i)
			var at := wonders.at + wonders.way * far
			coin.position = Vector3(at.x, SeaWonders.road(far) + 2.6 + 0.3 * sin(_time * 3.0 + i), at.y)
		else:
			var r := 5.0 + 17.0 * (i % 4) / 3.0
			var a := i * 2.4 + _time * (0.5 + 5.0 / r)
			var at := wonders.at + Vector2.from_angle(a) * r
			coin.position = Vector3(at.x, SeaWaves.height(at, world.clock) + 1.7, at.y)
		coin.rotation = Vector3(0, _time * 2.8 + i * 0.7, 0)


func _swim(me: SeaShip, on: bool) -> void:
	var ahead := me.ahead()
	for i in POD:
		var node := _pod[i]
		if not on or wonders.state == "end" and (wonders.time > 2.2 or _leap > 90.0):
			node.hide()
			continue
		var place := Vector2.ZERO
		var yaw := me.yaw
		var beat := 1.9
		var tall := 3.4
		var t := _time + i * 0.43
		if wonders.state == "there":
			var a := _time * 0.75 + i * TAU / POD
			place = wonders.at + Vector2.from_angle(a) * 9.0
			var to := Vector2.from_angle(a).orthogonal() * -1.0
			yaw = atan2(to.x, to.y)
		elif wonders.state == "ride" and not wonders.hoops.is_empty():
			var goal: Vector2 = wonders.hoops[0].at
			var to := (goal - me.at).normalized()
			yaw = atan2(to.x, to.y)
			var long := float(me.numbers.long) * 0.5
			place = me.at + to * (long + [12.0, 6.0, 6.0, -7.0, -7.0][i]) + to.orthogonal() * [0.0, 1.0, -1.0, 1.25, -1.25][i] * (float(me.numbers.wide) * 0.5 + 5.5)
			beat = 1.25
		else:  # all at once, high, in a fan
			var turn := (i - 2) * 0.28
			var to := ahead.rotated(turn)
			yaw = atan2(to.x, to.y)
			place = me.at + to * (float(me.numbers.long) * 0.5 + 9.0 + 5.0 * _leap)
			t = _leap * beat / 1.25
			tall = 7.5
		var k := fmod(t, beat) / (beat * 0.66)
		if wonders.state == "end" and _leap > 1.25:
			k = 2.0
		var high := sin(minf(k, 1.0) * PI) * (tall + 1.5) - 1.5
		node.visible = k < 1.0
		node.position = Vector3(place.x, SeaWaves.height(place, world.clock) + high, place.y)
		node.rotation = Vector3(-cos(minf(k, 1.0) * PI) * 0.95, yaw, 0.0)
		var under := k >= 1.0
		if under != _under[i]:
			_under[i] = under
			Puff.burst(self, node.position + Vector3(0, 1.2, 0), 14, 42.0, 5.0, Color("#eaffff"), 0.15)
