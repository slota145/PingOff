extends Furniture
## The hammock: a friend gives it a push. Who is tapped again and again goes all the way round!

var _cloth: Node3D
var _pillow: Node3D
var _wide := 0.05
var _phase := 0.0
## What is left of a turn all the way round.
var _loop := 0.0


func setup() -> void:
	stay = Vector2(8.0, 13.0)
	_cloth = node("Cloth")
	_pillow = node("Pillow")


func live(delta: float) -> void:
	var inside := HouseBits.here(self, lies[0]) != null
	_wide = lerpf(_wide, 0.17 if inside else 0.03, 1.0 - exp(-0.45 * delta))
	_phase += delta * 2.5
	_loop = move_toward(_loop, 0.0, delta * TAU / 1.25)
	_cloth.rotation.x = _wide * sin(_phase) - TAU * smoothstep(0.0, 1.0, _loop / TAU)


func arrive(who: Resident, slot: Node3D) -> void:
	if slot in lies:
		_wide = 0.35
		Sounds.play(self, "creak", -15.0, 1.3)
	else:
		who.eyes = "open"


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	if slot in stands:  # pushes when the hammock swings away
		var push := maxf(0.0, cos(_phase)) if t > 0.6 else 0.0
		who.wings = push * 0.8
		who.lean = Vector2(0.22 * push - 0.05, 0)
		if _wide < 0.42:
			_wide += delta * 0.12
		return
	who.eyes = "happy" if _wide > 0.3 or _loop > 0.0 else "sleep"


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO


func play() -> void:
	if _wide > 0.40 and _loop <= 0.0 and HouseBits.here(self, lies[0]):
		_loop = TAU
		_wide = 0.3
		Sounds.play(self, "whistle", -10.0, 0.8)
		var ring := create_tween()
		for i in 5:
			ring.tween_interval(0.24)
			ring.tween_callback(func() -> void: twinkle(Vector3(randf_range(-1.0, 1.0), 1.46 + randf_range(-0.8, 0.9), 0.5), 0.22))
	else:
		_wide = minf(_wide + 0.30, 0.62)
		Sounds.play(self, "creak", -13.0, 1.5)
		hop(_pillow, 0.25)
	super()
	invite(true)  # one swings, one pushes


## First somebody has to lie in it.
func free_slot() -> Node3D:
	return lies[0] if user_of(lies[0]) == null else stands[0] if user_of(stands[0]) == null else null
