extends DecorPiece
## A string of flags: sways in the breeze, flutters like mad after a tap.

var _cloth: ShaderMaterial
var _wind := 0.0
var _gust := 0.0
var _phase := 0.0


func setup() -> void:
	wide = 1.0
	tall = 1.5
	feet = [Vector3(-1.0, 0, 0.14), Vector3(-0.5, 0, 0.14), Vector3(0, 0, 0.14), Vector3(0.5, 0, 0.14), Vector3(1.0, 0, 0.14)]
	_cloth = ShaderMaterial.new()
	_cloth.shader = load("res://assets/shaders/decor_flags.gdshader")
	(node("Cloth") as MeshInstance3D).material_override = _cloth


func stand(where: Vector4) -> void:
	super(where)
	# in the first bay they hang between two toys
	scale.x = 0.78 if enclosure.map.bay == 0 else 0.9


func blocks() -> Array[Vector3]:
	var out := super()
	for i in out.size():
		out[i].x = spot.x + (out[i].x - spot.x) * scale.x
	return out


func live(delta: float) -> void:
	_gust = maxf(0.0, _gust - delta)
	_wind = move_toward(_wind, minf(_gust, 1.0), delta * 3.0)
	_phase = fmod(_phase + delta * (2.4 + 16.0 * _wind), TAU * 10.0)
	_cloth.set_shader_parameter("time", _phase)
	_cloth.set_shader_parameter("wind", _wind)


func play() -> void:
	_gust = 3.4
	Sounds.play(self, "glide", -10.0, 1.3)
	Puff.burst(decor, home + Vector3(-1.4, 0.9, 0.3), 26, 22.0, 5.0, Color.WHITE, 0.035, 1.1, Vector3(1, 0.15, 0), -1.0)
	cheer(3, ["flap", "hop"])


func visit() -> void:
	_gust = 1.8
