extends Furniture
## The tent: a nap under little lights.

const DARK := Color(0.62, 0.44, 0.32)

var _paints: Array[StandardMaterial3D] = []
var _glow: MeshInstance3D
var _body: Node3D
var _until := 0.0
var _shaken := 0.0


func setup() -> void:
	stay = Vector2(9.0, 15.0)
	_body = node("Body")
	for i in 3:
		var bulbs := node("Lights%d" % i) as MeshInstance3D
		var look := bulbs.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
		bulbs.set_surface_override_material(0, look)
		_paints.append(look)
	_glow = halo(Vector3(0, 0.75, 0.75), 2.4, Color(1.0, 0.78, 0.40, 0.30), self)


func live(delta: float) -> void:
	var party := time < _until
	for i in 3:
		var bright := 0.72 + 0.28 * sin(time * 1.7 + i * TAU / 3.0)
		if party:
			bright = 1.0 if int(time * 7.0) % 3 == i else 0.0
		_paints[i].albedo_color = DARK.lerp(Color(1.08, 1.05, 0.96), bright)
	_glow.scale = Vector3.ONE * (1.25 if party else 0.95 + 0.05 * sin(time * 1.3))
	_shaken = move_toward(_shaken, 0.0, delta * 0.9)
	_body.rotation.z = 0.05 * _shaken * sin(time * 22.0)
	_body.scale = Vector3(1.0 + 0.03 * _shaken * sin(time * 17.0), 1.0 + 0.004 * sin(time * 1.5) - 0.04 * _shaken * sin(time * 17.0), 1.0)


func arrive(who: Resident, _slot: Node3D) -> void:
	_shaken = 0.7
	Sounds.play(self, "coo", -12.0, who.pitch * 0.9)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	# the tent is narrow: wings close to the body, and big ones curl up a little
	who.wings = -0.26
	who.scale = Vector3.ONE * lerpf(1.0, clampf(1.32 / who.tall(), 0.78, 1.0), smoothstep(0.0, 0.5, t))
	who.eyes = "open" if time < _until else "sleep"
	if fmod(t, 2.4) < delta and t > 1.0:  # a dream comes out
		puff(Vector3(0, 1.0, 1.0), 2, Color("#fff0c8"), 0.07, 0.7, 0.9)


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.scale = Vector3.ONE
	_shaken = 0.4


func play() -> void:
	_until = time + 2.6
	_shaken = 1.0
	Sounds.play(self, "crystal", -9.0, 1.2)
	for i in 6:
		twinkle(Vector3([-0.75, 0.75].pick_random() * randf_range(0.5, 1.1), randf_range(0.6, 1.8), randf_range(0.0, 1.1)))
	super()
