extends FurnitureStory
## The penguin toilet: the lid is a penguin that likes to clap. Tapped: a whirlpool that spins whoever sits there, and paper without end.

const LONG := 4.6

var _lid: Node3D
var _seat: Node3D
var _handle: Node3D
var _water: Node3D
var _roll: Node3D
var _paper: Node3D
var _spin := 0.0


func setup() -> void:
	stay = Vector2(5.5, 7.5)
	_lid = part("Lid")
	_seat = part("Seat")
	_handle = part("Handle")
	_water = part("Water")
	_roll = part("Roll")
	_paper = part("Paper")


func live(delta: float) -> void:
	var sat := user_of(sits[0]) != null
	var flush := swell(0.35, 2.6, 0.4)
	_spin += delta * (0.3 + 13.0 * flush)
	_water.rotation.y = _spin
	_water.position = rest[_water] + Vector3(0, (0.14 if not sat else 0.03) * flush, 0)
	_water.scale = Vector3(1, 1, 1) * (1.0 + 0.05 * sin(time * 15.0) * flush)
	_handle.rotation.x = 0.9 * swell(0.0, 0.5, 0.12)
	# the lid nods, and claps when nobody is in the way
	var clap := absf(sin((clock - 2.6) * PI / 0.42)) if clock > 2.6 and clock < 2.6 + 0.42 * 4.0 else 0.0
	_lid.rotation.x = (0.05 + 0.04 * sin(time * 1.6)) + clap * (0.22 if sat else 1.48) + 0.05 * sin(time * 33.0) * flush
	_seat.rotation.x = -0.10 * clap if not sat else 0.0
	for k in 4:
		if past(2.6 + 0.42 * (k + 0.5)):
			Sounds.play(self, "click", -9.0, 0.75 + 0.12 * k)
	# paper: rolls out to the floor and back in again
	var out := way(0.6, 2.2) * (1.0 - smoothstep(3.6, LONG, clock)) if telling(LONG) else 0.0
	_paper.scale = Vector3(1, 1.0 + 1.9 * out, 1)
	_paper.rotation.x = 0.06 * sin(time * 2.0) + 0.16 * sin(clock * 9.0) * out
	_roll.rotation.x = 22.0 * out
	if past(0.05):
		Sounds.play(self, "click", -9.0, 0.7)
	if past(0.35):
		Sounds.play(self, "waterfall", -14.0, 1.5)
		Sounds.play(self, "bubbles", -12.0, 0.7)
	for k in 5:
		if past(0.6 + 0.4 * k):
			puff(node("Flush").position + Vector3(0, 0.12, 0), 6, Color("#a5dcff"), 0.035, 2.2)


func arrive(who: Resident, _slot: Node3D) -> void:
	Sounds.play(self, "boing", -17.0, 1.1 * who.pitch)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	super(who, slot, t, delta)
	if telling(3.2):  # round and round on the whirlpool
		var up := swell(0.4, 2.9, 0.4)
		who.position.y += (0.26 + 0.05 * sin(clock * 11.0)) * up
		who.rotate_object_local(Vector3.UP, TAU * 3.0 * smoothstep(0.4, 2.9, clock))
		who.wings = 0.75 * up
		if past(0.8):
			who.quack()
	elif t > 0.8:  # whistles and swings its feet
		who.lean.y = 0.09 * sin(t * 2.6)
		if beat(t, delta, 2.7, 1.2):
			Sounds.play(self, "whistle", -21.0, 1.3 * who.pitch)
			who.beak = 0.3
		elif beat(t, delta, 2.7, 1.7):
			who.beak = 0.0


func play() -> void:
	if not telling(LONG):
		begin()
	super()
