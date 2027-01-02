extends VillainMachine
## Queen Mew on her throne under a balloon, pulled by ten gulls in the caps of sailors.

const BIRDS := 5

var _birds: Array[MultiMesh] = []
var _wings: Array[MultiMesh] = []
var _ropes: MultiMesh
## How long the gulls of a side are free already (-1: they still pull).
var _free: Array[float] = [-1.0, -1.0]
var _spot: Array[Vector3] = []


func build() -> void:
	_take("machine_gull", {})
	_pieces = {"birds_l": [], "birds_r": [], "balloon": [_parts.Balloon]}
	_seat("foe_queen", self, Vector3(0, 2.25, 0.1), 1.75)
	for k in 2:
		_birds.append(_many("Body", BIRDS, ["birds_l", "birds_r"][k]))
		_wings.append(_many("WingL", BIRDS, ["birds_l", "birds_r"][k]))
		_wings.append(_many("WingR", BIRDS, ["birds_l", "birds_r"][k]))
	var rope := CylinderMesh.new()
	rope.top_radius = 0.07
	rope.bottom_radius = 0.07
	rope.height = 1.0
	rope.radial_segments = 5
	rope.rings = 0
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#b9824a")
	rope.material = look
	_ropes = MultiMesh.new()
	_ropes.transform_format = MultiMesh.TRANSFORM_3D
	_ropes.mesh = rope
	_ropes.instance_count = BIRDS * 2
	_hang(_ropes)
	_spot.resize(BIRDS * 2)


func _many(part: String, count: int, side: String) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = CityKit.mesh("foe_bird", part)
	many.instance_count = count
	(_pieces[side] as Array).append(_hang(many))
	return many


func _hang(many: MultiMesh) -> MultiMeshInstance3D:
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.custom_aabb = AABB(Vector3(-60, -20, -60), Vector3(120, 120, 120))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return node


func lose(part: String) -> void:
	if part == "balloon":  # it does not fall off: the air goes out of it until the end
		if _boomed:
			super(part)
		return
	_free[0 if part == "birds_l" else 1] = 0.0
	for node: GeometryInstance3D in _pieces[part]:
		node.material_overlay = null
	_pieces.erase(part)


func _move(delta: float) -> void:
	position.y += 0.7 * sin(_time * 1.3)
	if who.state == "come":
		position.y += 75.0 * (1.0 - smoothstep(0.0, 1.0, who.time / 2.4))
	var sway := Vector3(0.05 * sin(_time * 1.1), 0, 0.06 * sin(_time * 0.9) + 0.05 * sin(_time * 50.0) * _pain)
	if who.state == "open":
		sway.z += 0.14 * sin(_time * 3.1)
	if _parts.has("Balloon"):
		_parts.Balloon.rotation = sway
		var fat := 1.0 + 0.02 * sin(_time * 2.0) - 0.07 * _pain
		_parts.Balloon.scale = Vector3(fat, 2.0 - fat, fat)
		rotation.x = sway.x
		rotation.z = sway.z * 0.5
	for side in 2:
		if _free[side] >= 0.0:
			_free[side] += delta
		for k in BIRDS:
			_bird(side, k)
	if who.state == "beaten" and not _boomed and _parts.has("Balloon"):  # the air goes out of it
		var k := who.time / BOOM
		_parts.Balloon.scale = Vector3(1.0 + 0.25 * sin(_time * 23.0) * k, 1.0 - 0.3 * k, 1.0 + 0.25 * cos(_time * 23.0) * k)
		position += Vector3(sin(_time * 7.0) * 5.0, 3.0 * sin(_time * 9.0), cos(_time * 6.0) * 5.0) * k


func _bird(side: int, k: int) -> void:
	var s := -1.0 if side == 0 else 1.0
	var n := side * BIRDS + k
	var at := Vector3(s * (7.2 + 1.9 * (k % 3)), 3.0 + 2.6 * k - 1.5 * (k % 2) + 0.5 * sin(_time * 2.3 + n * 1.7), 4.5 - 2.4 * k + 2.6 * (k % 2) + 0.4 * cos(_time * 1.9 + n))
	var face := Basis(Vector3.UP, s * 0.5)
	var flap := 11.0
	var size := 1.5
	if who.state == "open" and _free[side] < 0.0:  # quite out of breath
		at.y -= 2.0
		flap = 20.0
	if _free[side] >= 0.0:
		var t := _free[side]
		at += Vector3(s * (16.0 * t + 4.0 * sin(t * 3.0 + k)), 9.0 * t + 5.0 * t * t, 9.0 * t * cos(n * 2.0))
		face = Basis(Vector3.UP, s * PI / 2.0)
		flap = 18.0
		size = 1.5 * clampf(2.6 - t, 0.0, 1.0)
	var rope := Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO)
	if _free[side] < 0.0 and not _boomed:
		var from := Vector3(s * 3.1, 2.4, 1.2 - 0.6 * k)
		var way := at - from
		var side_ := way.cross(Vector3.BACK).normalized()
		rope = Transform3D(Basis(side_, way, side_.cross(way.normalized())), (from + at) / 2.0)
	_ropes.set_instance_transform(n, rope)
	var body := Transform3D(face.scaled(Vector3.ONE * maxf(size, 0.001)), at)
	_birds[side].set_instance_transform(k, body)
	var beat := sin(_time * flap + n * 1.3) * 0.75 + 0.15
	for w in 2:
		var left := -1.0 if w == 0 else 1.0
		_wings[side * 2 + w].set_instance_transform(k, body * Transform3D(Basis(Vector3.BACK, left * beat), Vector3(left * 0.2, 0.08, 0.05)))
