extends Furniture
## The rocking seal: a calm ride, or a wild one.

var _rock: Node3D
var _tail: Node3D
var _much := 0.04
var _goal := 0.04
var _phase := 0.0
var _until := 0.0
## Somebody is at it until then.
var _here := 0.0


func setup() -> void:
	stay = Vector2(7.0, 11.0)
	_rock = node("Rock")
	_tail = node("Tail")


func live(delta: float) -> void:
	var rider := time < _here
	_goal = 0.30 if time < _until else 0.17 if rider else 0.035
	_much = lerpf(_much, _goal, 1.0 - exp(-3.0 * delta))
	_phase += delta * (2.6 + 5.0 * _much)
	var tilt := _much * sin(_phase)
	_rock.rotation.x = tilt
	_rock.position.z = 0.4 * tilt  # it rolls a little
	_tail.rotation = Vector3(-0.25 * _much / 0.3 * sin(_phase - 0.9), 0.0, 0.10 * sin(time * 2.3) + _much * 0.5 * sin(time * 11.0))


func arrive(who: Resident, _slot: Node3D) -> void:
	Sounds.play(self, "pet_seal", -14.0, 1.1)
	MenuBay.hearts(house, who, 2)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	_here = time + 0.25
	who.wings = clampf(_much * 3.0 * (0.6 + 0.4 * sin(_phase)), 0.0, 1.0) if _much > 0.2 else 0.0
	who.lean.x = -0.6 * _much * sin(_phase)  # leans against the swing
	if fmod(t, 3.4) < delta and t > 1.0:
		Sounds.play(self, "creak", -20.0, 1.5)


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO


func play() -> void:
	_until = time + 3.4
	Sounds.play(self, "pet_seal", -5.0)
	twinkle(Vector3(-0.35, 1.5, 0.5))
	twinkle(Vector3(0.35, 1.65, 0.5))
	super()
