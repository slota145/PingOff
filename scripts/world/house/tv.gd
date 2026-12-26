extends Furniture
## The television: every tap is another channel (assets/shaders/tv.gdshader), and those who watch take part.

const CHANNELS := 5
const LIGHT: Array[Color] = [Color.BLACK, Color("#7fd0ff"), Color("#ffe6b8"), Color("#a58bff"), Color("#ff9ad0"), Color("#ffd27a")]

var channel := 0
var _screen: ShaderMaterial
var _knob: Node3D
var _antenna: Array[Node3D] = []
var _glow: OmniLight3D
var _fuzz := 0.0
var _turn := 0.0
var _alone := 0.0


func setup() -> void:
	stay = Vector2(9.0, 14.0)
	_screen = ShaderMaterial.new()
	_screen.shader = load("res://assets/shaders/tv.gdshader")
	(node("Screen") as MeshInstance3D).material_override = _screen
	_knob = node("KnobUp")
	_turn = _knob.rotation.z
	_antenna = [node("AntennaL"), node("AntennaR")]
	_glow = OmniLight3D.new()
	_glow.omni_range = 2.6
	_glow.position = Vector3(-0.18, 0.85, 0.9)
	add_child(_glow)


func live(delta: float) -> void:
	_fuzz = move_toward(_fuzz, 0.0, delta * 2.4)
	_screen.set_shader_parameter(&"clock", time)
	_screen.set_shader_parameter(&"fuzz", minf(1.0, _fuzz))
	_knob.rotation.z = lerp_angle(_knob.rotation.z, _turn, 1.0 - exp(-12.0 * delta))
	for i in 2:
		_antenna[i].rotation.z = 0.02 * sin(time * 1.5 + i) + 0.14 * minf(1.0, _fuzz) * sin(time * 30.0 + i * 2.0)
	_glow.visible = channel > 0
	if channel > 0:
		_glow.light_energy = 0.7 + 0.12 * sin(time * 5.0) + 0.06 * sin(time * 13.0)
		if user_of(stands[0]) or user_of(stands[1]):
			_alone = 0.0
		else:  # nobody watches: it goes off by itself
			_alone += delta
			if _alone > 25.0:
				turn_to(0)


func turn_to(what: int) -> void:
	channel = what
	_alone = 0.0
	_fuzz = 1.3 if what > 0 else 0.6
	_turn -= PI / 3
	_glow.light_color = LIGHT[what]
	_screen.set_shader_parameter(&"channel", what)
	Sounds.play(self, "click", -10.0, 0.8)
	Sounds.play(self, "shake", -20.0, 1.8)


func arrive(who: Resident, _slot: Node3D) -> void:
	who.stance = "sit"
	who.eyes = "open"
	if channel == 0:
		turn_to(1 + randi() % CHANNELS)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	who.rotate_object_local(Vector3.UP, 0.75 * signf(slot.position.x))  # half to the screen, half to us
	who.watch = Vector2(-0.45 * signf(slot.position.x), 0.0)
	var beat := fmod(t + (0.4 if slot == stands[1] else 0.0), 2.6) < delta and t > 1.0
	match channel:
		1:  # fish! the beak waters
			who.stance = "sit"
			who.beak = maxf(0.0, sin(t * 6.0)) * 0.5 if fmod(t, 3.0) < 1.4 else 0.0
		2, 4:  # everybody dances along
			who.stance = "stand"
			who.eyes = "happy"
			if beat:
				who.trick("dance" if channel == 4 else "flap")
		3:  # leans with the rocket
			who.stance = "sit"
			who.lean = Vector2(0, 0.14 * sin(time * 2.3))
			who.eyes = "open"
		_:
			who.stance = "sit"
			who.eyes = "happy"
			if beat:
				who.trick("wave")
	if channel != 1:
		who.beak = 0.0
	if channel != 3:
		who.lean = Vector2.ZERO


func leave(who: Resident, _slot: Node3D) -> void:
	who.beak = 0.0
	who.lean = Vector2.ZERO
	who.watch = Vector2.INF


func play() -> void:
	turn_to(channel % CHANNELS + 1)
	for i in 3:
		twinkle(Vector3(randf_range(-0.4, 0.4), 1.9 + randf_range(-0.2, 0.2), 0.1), 0.14)
	if channel == 4:
		Sounds.play(self, "confetti", -12.0)
		for i in 3:
			puff(Vector3(0, 1.4, 0.4), 9, Toys.NOTES[i], 0.05, 3.4, -4.0)
		house.cheer(3)
	elif channel == 1:
		Sounds.play(self, "bubbles", -14.0)
	elif channel == 3:
		Sounds.play(self, "rocket", -20.0, 1.4)
	else:
		Sounds.play(self, "success", -14.0, 1.1)
	super()
	invite(true)
