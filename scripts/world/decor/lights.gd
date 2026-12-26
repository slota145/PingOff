extends DecorPiece
## A string of bulbs. They glow in turn; after a tap colours run along it in a wave and penguins dance.

const PARTY := 5.0
const TUNE: Array[float] = [1.0, 1.26, 1.5, 1.68, 2.0]

var _bulbs: Array[Node3D] = []
var _looks: Array[StandardMaterial3D] = []
var _halos: Array[StandardMaterial3D] = []
var _colors: Array[Color] = [Color("#ff4d50"), Color("#ffc928"), Color("#4fd14b"), Color("#43a9ff"), Color("#ff9430")]
var _party := 0.0
var _beat := -1


func setup() -> void:
	wide = 1.1
	tall = 1.5
	feet = [Vector3(-1.0, 0, 0.14), Vector3(-0.5, 0, 0.14), Vector3(0, 0, 0.14), Vector3(0.5, 0, 0.14), Vector3(1.0, 0, 0.14)]
	for i in 5:
		var bulb := node("Bulb%d" % i) as MeshInstance3D
		var look := (bulb.mesh.surface_get_material(0) as StandardMaterial3D).duplicate() as StandardMaterial3D
		bulb.material_override = look
		_bulbs.append(bulb)
		_looks.append(look)
		_halos.append((halo(Vector3(0, -0.12, 0), 0.62, _colors[i], bulb).mesh as QuadMesh).material as StandardMaterial3D)


func live(delta: float) -> void:
	_party = maxf(0.0, _party - delta)
	var beat := int(time * 6.0)
	if _party > 0.0 and beat != _beat and _party > 1.0 and beat % 2 == 0:
		Sounds.play(self, "bell", -20.0, TUNE[(beat / 2) % 5])
	_beat = beat
	for i in 5:
		var on: float
		if _party > 0.0:
			on = pow(0.5 + 0.5 * sin(time * 9.0 - i * TAU / 5.0), 2.0)
		else:
			on = 0.35 + 0.65 * maxf(0.0, sin(time * 1.3 - i * TAU / 5.0))
		_looks[i].albedo_color = Color.WHITE.lerp(Color(0.62, 0.62, 0.68), 1.0 - on)
		var glow := _colors[i] if _party <= 0.0 else _colors[(i + beat / 3) % 5]
		_halos[i].albedo_color = Color(glow, 0.12 + 0.60 * on)
		_bulbs[i].rotation.z = sin(time * 1.7 + i) * 0.05 + (sin(time * 10.0 + i) * 0.22 if _party > 0.0 else 0.0)
		_bulbs[i].scale = Vector3.ONE * (1.0 + (0.22 * on if _party > 0.0 else 0.0))


func play() -> void:
	_party = PARTY
	Sounds.play(self, "success", -12.0, 1.2)
	for who in decor.friends(home, 6, 9.0):
		_dance(who, 3)


func visit() -> void:
	_party = 2.6
	for who in decor.friends(home, 1, 6.0):
		_dance(who, 1)


func _dance(who: Resident, times: int) -> void:
	take(who)
	who.steps.append({"wait": randf_range(0.0, 0.35), "eyes": "happy"})
	who.steps.append({"face": randf_range(-0.5, 0.5)})
	for i in times:
		who.steps.append({"trick": "dance" if i % 2 == 0 else ["spin", "flap"].pick_random()})
	let_go(who)
