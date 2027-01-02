class_name SeaFoam
extends Node3D
## Little pictures that bubble up behind the ship: presents for pirate fame (Catalog.SEA_FOAMS), and behind a hero (HERO_TRAILS). The shapes are those of the smoke in floe_sparks.gd.

const MANY := 110

var _nodes: Array[MultiMeshInstance3D] = []
var _bits: Array[Dictionary] = []
var _kind := ""
var _gap := 0.0


func set_kind(id: String) -> void:
	if id == _kind:
		return
	_kind = id
	for node in _nodes:
		node.queue_free()
	_nodes.clear()
	_bits.clear()
	if id == "":
		return
	for shape: String in FloeSparks.SMOKES["smoke_" + id].shapes:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_colors = true
		many.mesh = FloeSparks.outlined(shape)
		many.instance_count = MANY
		many.visible_instance_count = 0
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		node.material_override = FloeSparks._film(true)
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.custom_aabb = AABB(Vector3(-900, -60, -900), Vector3(1800, 200, 1800))
		add_child(node)
		_nodes.append(node)


## body = where the ship is drawn.
func move(delta: float, me: SeaShip, body: Node3D, eye: Basis, on: bool) -> void:
	visible = on and _kind != ""
	if not visible:
		_bits.clear()
		return
	var look: Dictionary = FloeSparks.SMOKES["smoke_" + _kind]
	var pace := me.rush()
	if pace > 2.5:
		_gap -= delta * pace
		while _gap <= 0.0 and _bits.size() < MANY:
			_gap += 0.8
			var tints: Array = look.tints
			var shape := randi() % _nodes.size()
			var tint := Color(tints[(shape if _kind == "fish" else randi() % tints.size())] as String)
			var side := (1.0 if randf() < 0.5 else -1.0) * randf_range(0.55, 1.15)
			var at := body.global_transform * Vector3(side * float(me.numbers.wide) * 0.5, 0.5, -float(me.numbers.long) * randf_range(0.36, 0.5))
			var out := body.global_basis.x * signf(side) * randf_range(0.6, 2.0) - body.global_basis.z * 1.5
			_bits.append({"at": at, "move": out + Vector3.UP * randf_range(1.6, 3.4), "tint": tint, "shape": shape, "age": 0.0, "life": randf_range(1.5, 2.5), "size": randf_range(0.5, 0.95), "turn": randf_range(-0.5, 0.5), "spin": randf_range(-2.5, 2.5) if look.has("spins") else 0.0})
		_gap = maxf(_gap, -0.8)
	_age(delta, eye)


## Behind a hero at that place, who moves so; size = how big the hero is.
func follow(delta: float, at: Vector3, speed: Vector3, eye: Basis, size: float, on: bool, near := Vector3.INF) -> void:
	visible = _kind != ""
	if not visible:
		_bits.clear()
		return
	var look: Dictionary = FloeSparks.SMOKES["smoke_" + _kind]
	var pace := speed.length()
	if on and pace > 6.0:
		_gap -= delta * minf(pace, 42.0)
		var back := -speed / pace
		while _gap <= 0.0 and _bits.size() < MANY:
			_gap += 0.85
			var tints: Array = look.tints
			var shape := randi() % _nodes.size()
			var tint := Color(tints[(shape if _kind == "fish" else randi() % tints.size())] as String)
			var off := Vector3(randf_range(-1, 1), randf_range(-0.8, 0.8), randf_range(-1, 1)) * 0.6 * size
			_bits.append({"at": at + back * (size * 0.9 + randf() * pace * delta) + off, "move": off * 1.5 - back * pace * 0.10 + Vector3.UP * 0.5, "tint": tint, "shape": shape, "age": 0.0, "life": randf_range(0.9, 1.7), "size": randf_range(0.26, 0.46) * size, "turn": randf_range(-0.5, 0.5), "spin": randf_range(-3.0, 3.0) if look.has("spins") else 0.0})
		_gap = maxf(_gap, -0.8)
	_age(delta, eye, near)


## near = where the eye is: nothing may grow huge right before it.
func _age(delta: float, eye: Basis, near := Vector3.INF) -> void:
	var counts := PackedInt32Array()
	counts.resize(_nodes.size())
	var left: Array[Dictionary] = []
	for bit in _bits:
		bit.age += delta
		if bit.age >= bit.life:
			continue
		left.append(bit)
		var k: float = bit.age / bit.life
		bit.move = (bit.move as Vector3) * (1.0 - 1.1 * delta) + Vector3(0, 0.5 * delta, 0)
		bit.at = (bit.at as Vector3) + (bit.move as Vector3) * delta
		bit.turn += float(bit.spin) * delta
		var big := float(bit.size) * smoothstep(0.0, 0.12, k) * (1.0 - smoothstep(0.7, 1.0, k))
		if near != Vector3.INF:
			big *= smoothstep(2.0, 11.0, near.distance_to(bit.at))
		var many := _nodes[bit.shape].multimesh
		many.set_instance_transform(counts[bit.shape], Transform3D((eye * Basis(Vector3.BACK, bit.turn)).scaled_local(Vector3.ONE * maxf(big, 0.01)), bit.at))
		many.set_instance_color(counts[bit.shape], bit.tint)
		counts[bit.shape] += 1
	for i in _nodes.size():
		_nodes[i].multimesh.visible_instance_count = counts[i]
	_bits = left
