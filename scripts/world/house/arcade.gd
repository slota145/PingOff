extends Furniture
## The arcade machine: a penguin on the screen jumps over fish, all by itself or for whoever plays.

const NOTES: Array[float] = [1.0, 1.12, 1.26, 1.5, 1.68, 2.0]

var _hero: Node3D
var _fish: Array[Node3D] = []
var _stick: Node3D
var _buttons: Array[Node3D] = []
var _button_at: Array[Vector3] = []
var _sign: StandardMaterial3D
var _screen: StandardMaterial3D
var _glow: MeshInstance3D
var _low: Vector3
var _x := PackedFloat32Array([0.02, 0.36])
var _jump := INF
var _until := 0.0
var _won := 0.0
var _score := 0
## Somebody is at it until then.
var _here := 0.0


func setup() -> void:
	stay = Vector2(8.0, 12.0)
	_hero = node("Hero")
	_low = _hero.position
	_fish = [node("Fish0"), node("Fish1")]
	_stick = node("Stick")
	_buttons = [node("Button0"), node("Button1")]
	for button in _buttons:
		_button_at.append(button.position)
	_sign = _own_paint(node("Sign"))
	_screen = _own_paint(node("Screen"))
	_glow = halo(Vector3(0, 1.25, 0.55), 1.5, Color(0.45, 0.65, 1.0, 0.22), self)


## The colours of this part alone can change.
func _own_paint(part: Node3D) -> StandardMaterial3D:
	var mesh := part as MeshInstance3D
	var look := mesh.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
	mesh.set_surface_override_material(0, look)
	return look


func live(delta: float) -> void:
	var playing := time < _here or time < _until
	var quick := 0.42 if playing else 0.20
	_jump += delta * (1.6 if playing else 1.0)
	for i in 2:
		_x[i] -= quick * delta
		if _x[i] < -0.28:
			_x[i] = maxf(_x[1 - i] + randf_range(0.24, 0.34), 0.28)
		if _x[i] < _low.x + 0.10 and _x[i] > _low.x + 0.04 and _jump > 0.8:
			_jump = 0.0
			_score += 1
			if playing:
				Sounds.play(self, "beep", -21.0, NOTES[_score % NOTES.size()])
		_fish[i].position = Vector3(_x[i], -0.085 + 0.008 * sin(time * 9.0 + i), 0.0)
		_fish[i].visible = _x[i] < 0.27
	var f := clampf(_jump / 0.72, 0.0, 1.0)
	_hero.position = _low + Vector3(0, 0.155 * 4.0 * f * (1.0 - f) + 0.004 * absf(sin(time * 12.0)), 0)
	_hero.rotation.z = -TAU * smoothstep(0.2, 0.8, f) if _score % 4 == 0 else 0.0
	var win := time < _won
	_sign.albedo_color = Color.from_hsv(fmod(time * 1.5, 1.0), 0.35, 1.0) if win else Color.WHITE * (0.93 + 0.07 * sin(time * (9.0 if playing else 2.0)))
	_screen.albedo_color = Color(1.5, 1.35, 1.1) if win and int(time * 8.0) % 2 == 0 else Color.WHITE
	_glow.scale = Vector3.ONE * (1.0 + (0.12 if playing else 0.03) * sin(time * 5.0))
	_stick.rotation = Vector3(0.22 * sin(time * 7.3), 0, 0.30 * sin(time * 5.1)) if playing else Vector3.ZERO
	for i in 2:
		var down := 1.0 if playing and f < 0.35 and i == _score % 2 else 0.0
		_buttons[i].position.y = _button_at[i].y - 0.022 * down


func arrive(_who: Resident, _slot: Node3D) -> void:
	Sounds.play(self, "coin", -12.0, 1.3)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	_here = time + 0.25
	who.wings = 0.30 + 0.12 * sin(t * 13.0)
	who.lean = Vector2(0.06 + 0.03 * sin(t * 6.0), 0.11 * sin(time * 5.1))
	if fmod(t, 5.0) < delta and t > 1.0:
		_win(who)


func _win(who: Resident) -> void:
	_won = time + 1.4
	Sounds.play(self, "egg_upgrade", -12.0, 1.3)
	who.trick("hop")
	for i in 5:
		twinkle(Vector3(randf_range(-0.7, 0.7), randf_range(1.1, 2.2), 0.6), 0.2)


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO


func play() -> void:
	_until = time + 3.0
	_won = time + 0.9
	_jump = 0.0
	Sounds.play(self, "coin", -8.0, 1.2)
	Sounds.play(self, "power", -14.0, 1.5)
	super()
