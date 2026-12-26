extends DecorPiece
## Water jumps up and falls down; every tap makes it higher and changes its colour.

const COLOURS: Array[Color] = [Color("#7fdcff"), Color("#ff8fc4"), Color("#ffd23c"), Color("#7be08a"), Color("#b58cff")]

var _jet: Node3D
var _low: Node3D
var _high: Node3D
var _drops: CPUParticles3D
var _look: StandardMaterial3D
var _power := 0.0
var _left := 0.0
var _colour := 0
var _sound: AudioStreamPlayer


func setup() -> void:
	wide = 0.8
	tall = 1.5
	feet = [Vector3(0, 0, 0.72)]
	_jet = node("Jet")
	_low = node("WaterLow")
	_high = node("WaterHigh")
	_look = StandardMaterial3D.new()
	_look.albedo_color = COLOURS[0]
	_look.roughness = 0.2
	for part: Node3D in [_jet, _low, _high]:
		for mesh: MeshInstance3D in ([part] if part is MeshInstance3D else part.find_children("*", "MeshInstance3D", true, false)):
			mesh.material_override = _look
	var drop := Puff.ball(Color.WHITE, 0.045)
	(drop.material as StandardMaterial3D).vertex_color_use_as_albedo = true
	_drops = shower(drop, 46, 0.75, Vector3(0, 1.1, 0), Vector3.UP, 17.0, Vector2(1.5, 2.1), -7.5)
	_drops.color = COLOURS[0].lightened(0.35)
	model.add_child(_drops)
	_drops.emitting = true
	_sound = Sounds.loop(self, "waterfall", -24.0)


func live(delta: float) -> void:
	_left = maxf(0.0, _left - delta)
	if _left <= 0.0:
		_power = move_toward(_power, 0.0, delta * 1.5)
		_sound.stop()
	var beat := 1.0 + 0.05 * sin(time * 9.0) + 0.04 * sin(time * 13.7)
	_jet.scale = _jet.scale.lerp(Vector3(1.0 + _power * 0.10, (1.0 + _power * 0.62) * beat, 1.0 + _power * 0.10), 1.0 - exp(-6.0 * delta))
	_low.scale.y = 1.0 + 0.10 * sin(time * 3.0)
	_high.scale.y = 1.0 + 0.12 * sin(time * 4.1)
	_drops.position.y = 0.82 + 0.34 * _jet.scale.y
	_drops.initial_velocity_max = 2.1 + _power * 0.9
	_look.albedo_color = _look.albedo_color.lerp(COLOURS[_colour], 1.0 - exp(-4.0 * delta))
	_drops.color = _look.albedo_color.lightened(0.35)


func rest() -> void:
	_sound.stop()
	_power = 0.0
	_left = 0.0


func play() -> void:
	_power = minf(_power + 1.0, 3.0)
	_left = 5.0
	_colour = (_colour + 1) % COLOURS.size()
	if not _sound.playing:
		_sound.play()
	Sounds.play(self, "splash", -8.0, 0.9 + _power * 0.15)
	Puff.burst(decor, home + Vector3(0, 1.2, 0), 40, 32.0, 3.6 + _power, COLOURS[_colour], 0.05, 1.1)
	cheer(4, ["hop", "flap", "dance"], 8.0)


## Somebody comes to splash its face.
func visit() -> void:
	for who in decor.friends(home, 1, 7.0, land()):
		take(who)
		bring(who, enclosure.map.free_near(beside(Vector3(1.1, 0, 0.5))), false)
		who.steps.append({"call": func() -> void: who.steps.insert(1, {"face": toward(who.position)})})
		who.steps.append({"wait": 0.4, "eyes": "happy"})
		who.steps.append({"call": func() -> void:
			enclosure.drops(who.beak_position(), 16)})
		who.steps.append({"trick": "sneeze"})
		let_go(who)
