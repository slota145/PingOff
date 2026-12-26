extends FurnitureStory
## The ice cream machine: the cone flies to the guest, who licks it empty. Tapped: far too much ice cream comes out.

const LONG := 4.6
const SPRINKLES: Array[Color] = [Color("#f27d9d"), Color("#7cc8f0"), Color("#f8d35e"), Color("#8fd481")]
## Seconds of the visit when it licks.
const LICKS: Array[float] = [1.9, 2.8, 3.7, 4.6]

var _lever: Node3D
var _cone: Node3D
var _ice: Node3D
## How much ice cream is in the cone, and how near to the guest the cone is.
var _much := 1.0
var _goal := 1.0
var _near := 0.0
var _spin := 0.0


func setup() -> void:
	stay = Vector2(6.2, 7.0)
	_lever = part("Lever")
	_cone = part("Cone")
	_ice = part("Swirl")


func live(delta: float) -> void:
	var who := here(stands[0])
	var pull := maxf(swell(0.1, 2.6, 0.3), 0.8 * float(who == null and _much < 0.95 and not telling(LONG)))
	_lever.rotation.x = lerpf(_lever.rotation.x, 1.15 * pull, 1.0 - exp(-12.0 * delta))
	if telling(LONG) and who == null:
		_goal = 0.05 if clock < 0.3 else lerpf(0.05, 1.9, way(0.4, 2.5)) if clock < 3.4 else 1.0
	elif who == null:
		_goal = 1.0
		_near = move_toward(_near, 0.0, delta * 2.0)
	var pace := 4.0 if telling(LONG) else 1.6 if _goal > _much else 9.0
	_much = lerpf(_much, _goal, 1.0 - exp(-pace * delta))
	_spin += delta * (7.0 * pull if _goal > _much + 0.02 else 0.0)
	var fat := maxf(0.0, _much - 1.0)
	_ice.visible = _much > 0.06
	_ice.scale = Vector3(minf(_much, 1.0) * 0.5 + 0.5 + fat * 0.75, _much, minf(_much, 1.0) * 0.5 + 0.5 + fat * 0.75) * lerpf(1.0, 1.0 + 0.03 * sin(time * 9.0), minf(fat * 3.0, 1.0))
	_ice.rotation = Vector3(0.16 * fat * sin(clock * 6.0), _spin, 0.16 * fat * cos(clock * 5.0))
	if _near <= 0.0:
		_cone.position = rest[_cone] + Vector3(0, 0, 0.10 * fat)  # it bends out from under the tap
		_cone.rotation = Vector3(0.12 * fat, 0, 0)
	if past(0.1):
		Sounds.play(self, "click", -8.0, 0.8)
		Sounds.play(self, "bubbles", -13.0, 0.6)
	if past(2.6) and who == null:
		Sounds.play(self, "boing", -8.0, 0.8)
	if past(3.4) or past(1.2):
		for color in SPRINKLES:
			puff(_cone.position + Vector3(0, 0.75, 0), 6, color, 0.028, 2.4, -5.0)
		Sounds.play(self, "crystal", -12.0, 1.4)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	super(who, slot, t, delta)
	_near = smoothstep(0.5, 1.2, t) * (1.0 - smoothstep(5.3, 5.9, t))
	var hold := beak_of(who) + who.basis.z * 0.16 + Vector3(0, -0.42, 0)
	_cone.position = rest[_cone].lerp(hold, _near) + Vector3(0, 0.10 * sin(_near * PI), 0.25 * sin(_near * PI))
	_cone.rotation = Vector3(-0.25 * _near, 0, 0.05 * sin(time * 3.0) * _near)
	who.wings = 0.30 * _near
	for i in LICKS.size():
		if t >= LICKS[i] and t - delta < LICKS[i]:
			_goal = [0.72, 0.48, 0.24, 0.0][i]
			_chew[slot] = time + 0.5
			Sounds.play(self, "munch", -13.0, who.pitch * 1.3)
			puff(beak_of(who), 5, Color("#ffd3df"), 0.03, 1.2)
	if t < delta * 1.5:
		_goal = 1.0
	if t >= 5.0 and t - delta < 5.0:
		MenuBay.hearts(house, who, 2)
		who.eyes = "happy"


func play() -> void:
	if not telling(LONG):
		begin()
	super()
