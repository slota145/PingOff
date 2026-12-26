extends Furniture
## The bath: warm water, a lot of foam and a duck.

var _foam: Node3D
var _water: Node3D
var _duck: Node3D
var _duck_at: Vector3
var _until := 0.0
var _next := 1.0


func setup() -> void:
	stay = Vector2(8.0, 13.0)
	_foam = node("Foam")
	_water = node("Water")
	_duck = node("Duck")
	_duck_at = _duck.position


func live(delta: float) -> void:
	var busy := not guests().is_empty()
	var run := time < _until
	_water.visible = run
	_water.scale = Vector3(1.0 + 0.1 * sin(time * 31.0), 1.0, 1.0 + 0.1 * cos(time * 27.0))
	_foam.scale = Vector3(1, 1.0 + (0.05 if busy else 0.02) * sin(time * 2.3) + (0.12 if run else 0.0), 1)
	_duck.position = _duck_at + Vector3(0.05 * sin(time * 0.7), 0.02 * sin(time * 2.1), 0.04 * cos(time * 0.9))
	_duck.rotation = Vector3(0.06 * sin(time * 2.1), 0.5 * sin(time * 0.45), 0.08 * cos(time * 1.7))
	_next -= delta
	if _next <= 0.0:
		_next = randf_range(0.5, 1.0) if busy or run else randf_range(2.5, 4.0)
		puff(Vector3(randf_range(-0.7, 0.7), 0.95, 0), 3 if busy else 1, Color("#ecfaff"), 0.07, 1.0, 0.7)


func arrive(who: Resident, _slot: Node3D) -> void:
	who.stance = "stand"  # sitting, the feet would come out through the side
	Sounds.play(self, "splash", -10.0, 1.2)
	puff(to_local(who.global_position) + Vector3(0, 0.6, 0), 24, Color("#dff8ff"), 0.05, 3.2)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	if fmod(t, 3.1) < delta and t > 1.0:
		who.trick("flap")
		Sounds.play(self, "bubbles", -16.0, randf_range(1.0, 1.2))


func leave(who: Resident, _slot: Node3D) -> void:
	Sounds.play(self, "shake", -13.0, who.pitch)
	puff(to_local(who.global_position) + Vector3(0, 0.7, 0), 16, Color("#dff8ff"), 0.05, 2.8)


func play() -> void:
	_until = time + 2.6
	hop(_foam, 0.08)
	Sounds.play(self, "bubbles", -8.0)
	puff(Vector3(0, 0.95, 0), 18, Color("#f2fbff"), 0.09, 1.8, 0.5)
	super()
