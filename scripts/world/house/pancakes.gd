extends FurnitureStory
## The pancake machine: batter, a somersault high in the air, and a pile that the guests eat from the top.
## Every second pancake lands on the head of the cook.

const LONG := 5.6

var _lever: Node3D
var _lever_turn: Basis
var _button: Node3D
var _pan: Node3D
var _batter: Node3D
var _stream: Node3D
var _cake: Node3D
var _pile: Array[Node3D] = []
var _left := 5
var _on_head := false
var _refill := 0.0
var _drop := 0.0


func setup() -> void:
	stay = Vector2(6.5, 9.0)
	_lever = part("Lever")
	_lever_turn = _lever.basis
	_button = part("Button")
	_pan = part("Pan")
	_batter = part("Batter")
	_stream = part("Stream")
	_cake = part("Pancake")
	_cake.hide()
	for i in 5:
		_pile.append(part("Stack%d" % i))


func live(delta: float) -> void:
	var pull := swell(0.0, 1.0, 0.25)
	_lever.basis = _lever_turn * Basis(Vector3.BACK, -1.25 * pull)
	_button.position = rest[_button] + Vector3(0, -0.07 * pull, 0)
	# batter: a slow drip of its own, a real pancake when tapped
	_drop = fmod(time * 0.35, 1.0)
	var pour := swell(0.2, 1.1, 0.2) if telling(LONG) else 0.55 * smoothstep(0.0, 0.1, _drop) * (1.0 - smoothstep(0.5, 0.6, _drop))
	_stream.visible = pour > 0.02
	_stream.scale = Vector3(pour * (1.0 + 0.1 * sin(time * 24.0)), 1.0, pour * (1.0 + 0.1 * cos(time * 21.0)))
	var spread := lerpf(0.35, 1.0, way(0.3, 1.2)) if telling(1.5) else smoothstep(LONG - 0.6, LONG, clock)
	_batter.visible = spread > 0.02
	_batter.scale = Vector3(maxf(spread, 0.02), 1.0, maxf(spread, 0.02))
	_pan.rotation = Vector3(0.30 * swell(1.7, 2.1, 0.12) - 0.10 * swell(1.4, 1.75, 0.15), 0, 0.012 * sin(time * 40.0) * swell(0.8, 1.7))
	if past(0.05):
		Sounds.play(self, "click", -8.0, 0.8)
	if past(0.3):
		Sounds.play(self, "bubbles", -13.0, 0.7)
	if past(1.4):
		_on_head = not _on_head
		puff(_pan.position + Vector3(0, 0.1, 0), 8, Color.WHITE, 0.06, 1.2, 0.5)
	if past(1.8):
		Sounds.play(self, "boing", -8.0, 1.2)
	_flight()
	for i in 5:
		var there := 1.0 if i < _left else 0.0
		size_of(_pile[i], move_toward(_pile[i].scale.x if _pile[i].visible else 0.0, there, delta * 5.0))
	var squash := swell(2.95, 3.4, 0.1)
	_pile[4].position = rest[_pile[4]] + Vector3(0, 0.006 * sin(time * 2.0) - 0.03 * squash, 0)
	if _left < 5 and time > _refill:
		_left += 1
		_refill = time + 0.7
		Sounds.play(self, "click", -20.0, 1.6)


## The pancake in the air: out of the pan, round the front of the machine, onto the pile or onto a head.
func _flight() -> void:
	if _flights.has(_cake) and _flights[_cake].is_running():
		return
	if not telling(LONG) or clock < 1.45:
		_cake.hide()
		return
	if clock > 4.7:
		if past(4.7) and not (feed(_cake, stands[0], _cake.position, 0.5) or feed(_cake, stands[1], _cake.position, 0.5)):
			Sounds.play(self, "click", -14.0, 1.4)
		elif not past(4.7) and clock > 4.72:
			size_of(_cake, _cake.scale.x - 0.12 if _cake.visible else 0.0)
		return
	size_of(_cake, 1.0)
	var k := way(1.8, 3.0)
	var goal := rest[_pile[mini(maxi(_left, 1), 5) - 1]] + Vector3(0, 0.12, 0)
	var cook := here(stands[0])
	if cook == null:
		cook = here(stands[1])
	var hat := _on_head and cook != null
	if hat:
		goal = to_local(cook.global_position) + Vector3(0, cook.tall() - 0.05, 0)
	var bow := 4.0 * k * (1.0 - k)
	_cake.position = rest[_cake].lerp(goal, smoothstep(0.0, 1.0, k)) + Vector3(0, 1.35 * bow, (0.35 if hat else 0.75) * bow)
	_cake.rotation = Vector3(TAU * 2.0 * k, 0, 0.12 * sin(clock * 8.0) if k >= 1.0 and hat else 0.0)
	if past(3.0):
		Sounds.play(self, "splash", -14.0, 1.6)
		puff(goal, 10, Color("#f0b45c"), 0.035, 1.8)
		if hat:
			cook.quack()
			cook.trick("wobble")


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	super(who, slot, t, delta)
	if telling(LONG):
		who.wings = 0.35 * swell(1.6, 3.0)  # catches it, or tries to
		return
	if slot == stands[1] and t > 0.6 and beat(t, delta, 2.2, 1.2) and _left > 1:
		_left -= 1
		_refill = time + 3.0
		_pile[_left].hide()
		feed(_cake, slot, rest[_pile[_left]], 0.5)
	elif slot == stands[0] and beat(t, delta, 9.0, 0.9):
		begin()


func play() -> void:
	if not telling(LONG):
		begin()
	super()
	invite(true)
