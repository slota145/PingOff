extends Furniture
## The fire in the ice: warm, crackling, good for marshmallows. A tap makes it magic: blue, green or pink.

const SPARK: Array[Color] = [Color("#7fc4ff"), Color("#b6f27a"), Color("#ff8ac8")]
const FIRE := Color("#ffb347")

var _flames: Array[Node3D] = []
var _magic: ShaderMaterial
var _light: OmniLight3D
var _glow: MeshInstance3D
var _sticks: Array[Node3D] = []
var _sweets: Array[StandardMaterial3D] = []
var _flare := 0.0
var _color := 0.0
var _kind := 0
var _next := 1.0


func setup() -> void:
	stay = Vector2(8.5, 11.0)
	_magic = ShaderMaterial.new()
	_magic.shader = load("res://assets/shaders/magic_fire.gdshader")
	for i in 5:
		_flames.append(node("Flame%d" % i))
		(_flames[i] as MeshInstance3D).material_override = _magic
	_light = OmniLight3D.new()
	_light.light_color = FIRE
	_light.omni_range = 3.4
	_light.position = Vector3(0, 0.75, 0.75)
	add_child(_light)
	Sounds.loop(self, "fire", -14.0).play()
	_glow = halo(Vector3(0, 0.65, 0.42), 1.9, Color(1.0, 0.62, 0.25, 0.32), self)
	for i in 2:
		_sticks.append(HouseBits.stick(self))
		_sweets.append((_sticks[i].get_child(1) as MeshInstance3D).mesh.surface_get_material(0) as StandardMaterial3D)


func live(delta: float) -> void:
	_flare = move_toward(_flare, 0.0, delta * 0.55)
	_color = move_toward(_color, 0.0, delta / 5.0)
	var tint := smoothstep(0.0, 0.25, _color)
	_magic.set_shader_parameter(&"much", tint)
	for i in 5:
		var up := 1.0 + 0.13 * sin(time * (9.0 + i * 1.7) + i) + 0.08 * sin(time * (17.0 + i)) + 0.45 * _flare
		_flames[i].scale = Vector3(1.0 + 0.10 * _flare - 0.05 * sin(time * 9.0 + i), up, 1.0)
		_flames[i].rotation.z = 0.09 * sin(time * (3.1 + 0.6 * i) + i * 1.9)
	var bright := 1.0 + 0.10 * sin(time * 11.0) + 0.07 * sin(time * 17.3) + 0.9 * _flare
	_light.light_energy = 1.1 * bright
	_light.light_color = FIRE.lerp(SPARK[_kind], tint)
	_glow.scale = Vector3.ONE * (0.92 + 0.08 * bright)
	_next -= delta
	if _next <= 0.0:  # sparks
		_next = randf_range(0.7, 1.6)
		puff(Vector3(randf_range(-0.15, 0.15), 0.55, 0.15), 3, FIRE.lerp(SPARK[_kind], tint), 0.022, 1.7, 0.6)
	for i in 2:
		if _sticks[i].visible and HouseBits.here(self, stands[i]) == null:
			_sticks[i].hide()


func arrive(who: Resident, _slot: Node3D) -> void:
	who.eyes = "happy"


## Holds a marshmallow over the fire, blows on it, eats it.
func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	var i := stands.find(slot)
	var stick := _sticks[i]
	who.rotate_object_local(Vector3.UP, 0.45 * signf(slot.position.x))
	who.wings = 0.42
	if t < 0.6:
		return
	var form: Dictionary = Penguin.SHAPES[who.species]
	var wide := float(form["body"].x)
	var side := -signf(slot.position.x)  # in the wing at the side of the fire
	var from := to_local(who.global_transform * Vector3(-side * wide * 0.72, float(form["head_z"]) * 0.52, wide * 0.72))
	var over := Vector3(0.24 * signf(slot.position.x), 0.72 + 0.03 * sin(t * 2.0), 0.55)
	var beak := to_local(who.global_transform * Vector3(0, float(form["head_z"]), float(form["head"]) + 0.12))
	var eating := smoothstep(5.4, 6.0, t)
	var to := over.lerp(beak, eating)
	stick.visible = t < 7.4
	stick.position = to - (to - from).normalized() * 0.62
	stick.look_at(to_global(to), Vector3.UP, true)
	_sweets[i].albedo_color = Color.WHITE.lerp(Color("#d9964e"), smoothstep(1.2, 5.2, t))
	if t >= 6.1 and t < 7.4:
		who.beak = maxf(0.0, sin(t * 14.0))
		if t - delta < 6.1:
			Sounds.play(self, "munch", -9.0, who.pitch)
	else:
		who.beak = 0.0
	if t >= 7.4 and t - delta < 7.4:
		MenuBay.hearts(house, who, 2)


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.beak = 0.0


func play() -> void:
	_kind = (_kind + 1) % 3
	_magic.set_shader_parameter(&"kind", _kind)
	_flare = 1.0
	_color = 1.0
	hop(node("Logs"), 0.06, 0.3)
	Sounds.play(self, "boost", -13.0, 0.9)
	Sounds.play(self, "fireworks", -17.0, 1.3)
	puff(Vector3(0, 0.6, 0.35), 26, SPARK[_kind], 0.035, 3.4, -2.0)
	puff(Vector3(0, 0.6, 0.35), 12, Color("#fff3b0"), 0.03, 4.0, -2.0)
	for i in 4:
		twinkle(Vector3(randf_range(-0.7, 0.7), randf_range(0.8, 1.9), 0.6), randf_range(0.14, 0.24))
	super()
	invite(true)
