extends Furniture
## The swing: higher and higher.

const BEAT := 2.15

var _seat: Node3D
var _much := 0.05
var _phase := 0.0
var _until := 0.0
var _side := 1.0
## Somebody is at it until then.
var _here := 0.0


func setup() -> void:
	stay = Vector2(8.0, 12.0)
	_seat = node("Swing")


func live(delta: float) -> void:
	var rider := time < _here
	var goal := 0.52 if time < _until and rider else 0.36 if rider or time < _until else 0.03
	_much = move_toward(_much, goal, delta * (0.30 if goal > _much else 0.12))
	_phase += delta * BEAT
	_seat.rotation = Vector3(-_much * sin(_phase), 0, 0.012 * sin(time * 1.1))
	var side := signf(cos(_phase))
	if side != _side:
		_side = side
		if _much > 0.2:
			Sounds.play(self, "creak", -23.0, 1.5 if side > 0.0 else 1.3)


func arrive(who: Resident, _slot: Node3D) -> void:
	_phase = 0.0
	who.quack()


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	_here = time + 0.25
	who.lean.x = -0.30 * _much * cos(_phase)  # swings along with the whole body
	who.wings = clampf((_much - 0.25) * 4.0, 0.0, 1.0) * maxf(0.0, sin(_phase)) * 0.6
	if _much > 0.42 and fmod(_phase, TAU) > PI / 2.0 and fmod(_phase, TAU) - delta * BEAT <= PI / 2.0:
		MenuBay.hearts(house, who, 1)
		Sounds.play(self, "glide", -18.0, 1.4)
	if fmod(t, 4.0) < delta and t > 1.0:
		who.eyes = "happy"


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO


func play() -> void:
	_until = time + 6.0
	_much = maxf(_much, 0.22)
	Sounds.play(self, "glide", -11.0, 1.2)
	super()
