extends SeaPet
## The turtle: walks very slowly, looks around with its long neck, hides in its shell when somebody runs by, swims gracefully.
## Tapped: spins like a top in its shell, and comes out dizzy.

const NEED := 0.45
const SEA := Rect2(0.4, 0.2, 6.2, 3.4)
const WALK := 0.30
const SPIN := 1.9
const DIZZY := 2.4

enum Doing { STAND, WALK, SWIM, OUT }

var _doing := Doing.STAND
var _left := 3.0
## In the shell: 0..1, and for how long it stays there.
var _in := 0.0
var _hidden := 0.0
var _spin := 0.0
var _turned := 0.0
var _glide := Vector3.ZERO
var _dizzy := 0.0
var _steps := 0.0
var _walk := 0.0
var _swim := 0.0
var _look := Vector3.ZERO
var _look_goal := Vector3.ZERO
var _next_turn := 0.0
## Where it goes into the water or comes out: snow, water.
var _gate := PackedVector3Array()
var _stars: Node3D


func setup() -> void:
	super()
	radius = 0.38
	tall = 0.5
	hub = Vector3(0, 0.02, -0.05)
	var at_edge := sea.shore(enclosure.map, 1, Vector3(1.8, 0, 2.8))
	position = at_edge[0] if not at_edge.is_empty() else enclosure.map.random_place(1)
	rotation.y = randf_range(-0.6, 0.6)
	_stars = Node3D.new()
	var star := Puff.ball(Color("#ffd23c"), 0.035)
	for i in 3:
		var one := MeshInstance3D.new()
		one.mesh = star
		one.position = Vector3(sin(i * TAU / 3.0), 0, cos(i * TAU / 3.0)) * 0.20
		_stars.add_child(one)
	_stars.hide()
	add_child(_stars)
	_pose(0.0)


func _process(delta: float) -> void:
	super(delta)
	if leaping() and not unseen:
		_pose(delta)


func live(delta: float) -> void:
	if moved_out(NEED):
		_doing = Doing.SWIM
		return
	if _spin > 0.0 or _hidden > 0.0:
		_in_shell(delta)
	else:
		_left -= delta
		match _doing:
			Doing.STAND:
				_stand()
			Doing.WALK:
				_steps += step(delta * (1.0 if _dizzy <= 0.0 else 0.0))
				if not going() or _left < 0.0:
					_reached()
			Doing.SWIM, Doing.OUT:
				_paddle(delta)
	if swimmer:
		keep_clear(delta, NEED)
	else:
		give_way(delta, 0.70)
		_afraid()
	if not unseen:
		_pose(delta)


func _rest(seconds: float) -> void:
	_doing = Doing.STAND
	_left = seconds
	_way = PackedVector3Array()


func _stand() -> void:
	if _left > 0.0 or _dizzy > 0.0:
		return
	var map := enclosure.map
	var luck := randf()
	if luck < 0.34 and not quiet():
		_gate = sea.shore(map, map.land_at(position), position)
		if not _gate.is_empty():
			_doing = Doing.WALK
			_left = 40.0
			go(_gate[0], WALK)
			return
	if luck < 0.8:
		_gate = PackedVector3Array()
		var there := map.free_near(position + Vector3(randf_range(-1.6, 1.6), 0, randf_range(-1.2, 1.2)))
		if map.land_at(there) == map.land_at(position) and not (enclosure.egg.active and enclosure.egg.blocks(there)):
			_doing = Doing.WALK
			_left = 14.0
			go(there, WALK)
			return
	_rest(randf_range(2.0, 5.0))


func _reached() -> void:
	var gate := _gate
	_gate = PackedVector3Array()
	if gate.is_empty() or position.distance_to(gate[0]) > 0.2 or quiet() or _swimmers_near(gate[1]):
		_rest(randf_range(3.0, 7.0))
		return
	_doing = Doing.SWIM
	_left = randf_range(16.0, 32.0)
	swimmer = true
	_route.clear()
	leap(gate[1], 0.7)
	_leap.tween_callback(func() -> void: wet(position, 26, 3.4, -11.0))


func _swimmers_near(there: Vector3) -> bool:
	return enclosure.residents.any(func(who: Resident) -> bool: return who.position.distance_to(there) < 1.0) \
		or enclosure.pets.any(func(pet: Pet) -> bool: return pet != self and pet.position.distance_to(there) < 1.1)


func _paddle(delta: float) -> void:
	var there := swim(delta, 0.42 + 0.30 * maxf(0.0, sin(time * 2.6 + 0.6)), 1.3)
	if _doing == Doing.OUT:
		if there and _spin <= 0.0:
			var gate := _gate
			_gate = PackedVector3Array()
			if gate.is_empty() or position.distance_to(gate[1]) > 0.8 or not enclosure.map.is_free(gate[0]) or _somebody(gate[0]) \
					or (enclosure.egg.active and enclosure.egg.blocks(gate[0])):
				_doing = Doing.SWIM
				_left = 4.0
				return
			swimmer = false
			under = 0.0
			_rest(randf_range(2.0, 4.0))
			wet(position, 18, 3.0, -13.0)
			leap(gate[0], 0.7)
		return
	if _left < 0.0:
		_gate = sea.shore(enclosure.map, -1, position)
		if not _gate.is_empty():
			_doing = Doing.OUT
			swim_to(_gate[1], NEED)
			return
		_left = 5.0
	if there:
		swim_to(sea.spot(SEA, NEED + 0.05), NEED)


func _somebody(there: Vector3) -> bool:
	return enclosure.residents.any(func(who: Resident) -> bool: return who.position.distance_to(there) < 0.9)


## A penguin that runs, slides or comes very close: quickly into the shell.
func _afraid() -> void:
	if _spin > 0.0:
		return
	var who := friend(1.5)
	if who == null or not who.walking():
		return
	var fast := float(who.steps[0].get("speed", 1.0)) > 1.6
	if fast or who.position.distance_to(position) < 0.85:
		if _hidden <= 0.0:
			sound("click", -12.0, 0.8)
		_hidden = maxf(_hidden, randf_range(1.2, 2.0))


# --- in the shell ---

func play() -> void:
	sound("skate", -9.0, 1.25)
	_spin = SPIN
	_hidden = 0.0
	_dizzy = 0.0
	_way = PackedVector3Array()
	# slides a little to where there is room
	_glide = Vector3(randf_range(-1.0, 1.0), 0, randf_range(-0.6, 0.6)).normalized() * 0.9
	if not unseen and not leaping():
		if swimmer:
			wet(position, 22, 3.6)
		else:
			Puff.burst(enclosure, position + Vector3(0, 0.05, 0), 12, 80.0, 2.4, Color.WHITE, 0.045, 0.6)


func _in_shell(delta: float) -> void:
	_hidden = maxf(0.0, _hidden - delta)
	if _spin <= 0.0:
		return
	_spin = maxf(0.0, _spin - delta)
	var to := position + _glide * (_spin / SPIN) * delta * 1.4
	if (sea.room(to) > NEED) if swimmer else _room_for(to):
		position = to
		if not swimmer:
			position.y = enclosure.map.height_at(position)
	else:
		_glide = _glide.rotated(Vector3.UP, 2.2)  # bounces off
	if _spin <= 0.0:
		_dizzy = DIZZY
		_turned = 0.0
		if _doing == Doing.WALK:
			_rest(DIZZY + 1.0)
		sound("boing", -12.0, 1.2)


func _room_for(there: Vector3) -> bool:
	return enclosure.map.is_free(there) and enclosure.residents.all(func(who: Resident) -> bool:
		return who.position.distance_to(there) > 0.75 or who.position.distance_to(there) > who.position.distance_to(position))


func _pose(delta: float) -> void:
	blink(delta)
	var soft := 1.0 - exp(-7.0 * delta) if delta > 0.0 else 1.0
	_dizzy = maxf(0.0, _dizzy - delta)
	if leaping() and _spin > 0.0:  # tapped in the middle of a jump: spins in the air
		_spin = maxf(0.0, _spin - delta)
		_dizzy = DIZZY if _spin <= 0.0 else 0.0
	if _dizzy > 0.0:
		joy = minf(joy, 0.0)
	var wet_ := position.y < -0.35 and not leaping()
	_swim = lerpf(_swim, 1.0 if wet_ else 0.0, soft)
	_walk = lerpf(_walk, 1.0 if _doing == Doing.WALK and going() and _in < 0.2 else 0.0, soft)
	_in = move_toward(_in, 1.0 if _spin > 0.0 or _hidden > 0.0 or under > 0.3 else 0.0, delta * (7.0 if _spin > 0.0 or _hidden > 0.0 else 2.2))
	if _spin > 0.0:
		_turned += delta * 19.0 * sqrt(_spin / SPIN)
	elif _turned != 0.0:
		_turned = 0.0
	var beat := time * 2.6
	var foot := _steps * 11.0
	var out := 1.0 - _in
	# the whole turtle: waddles on land, rises and falls with every stroke in the water
	var rock := sin(foot) * 0.07 * _walk + sin(time * 1.3) * 0.04 * _swim + sin(_dizzy * 7.0) * 0.10 * smoothstep(0.0, 0.8, _dizzy) + sin(time * 19.0) * 0.03 * signf(_hidden)
	var pitch := -0.08 * out * (1.0 - _swim) + sin(beat) * 0.07 * _swim + (sin(time * 15.0) * 0.06 if _spin > 0.0 else 0.0)
	var up := -0.05 * _in * (1.0 - _swim) + absf(sin(foot)) * 0.018 * _walk - 0.13 * _swim + sin(beat + 0.7) * 0.03 * _swim - under * 0.6
	hold(Basis(Vector3.UP, _turned) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, rock), Vector3(0, 0.02 + up, -0.05 * out))
	var breath := 1.0 + sin(time * 1.8) * 0.012
	bend("Shell", Vector3.ZERO, Vector3.ZERO, Vector3(breath, 1.0 / breath, breath))
	_neck(delta, soft, out)
	# flippers: diagonal steps on land, great slow strokes in the water
	var size := Vector3.ONE * maxf(0.12, 1.0 - _in * 0.88)
	var fear := -0.10 * _in
	for s: float in [1.0, -1.0]:
		var side := "L" if s > 0.0 else "R"
		var walk := foot + (0.0 if s > 0.0 else PI)
		var stroke := sin(beat - 0.5) * _swim
		var spread := 0.35 if leaping() else 0.0
		bend("Front" + side, Vector3(cos(walk) * 0.10 * _walk + cos(beat) * 0.35 * _swim, s * (sin(walk) * 0.42 * _walk + 0.10 * _swim), s * (maxf(0.0, cos(walk)) * 0.28 * _walk + stroke * 0.55 + spread + 0.12 * _swim)),
			Vector3(s * fear, 0.02 * _in, fear * -0.4), size)
		bend("Back" + side, Vector3(0, s * (-sin(walk) * 0.35 * _walk + sin(beat * 1.0 + s) * 0.18 * _swim), s * (maxf(0.0, -cos(walk)) * 0.20 * _walk + sin(beat - 1.4) * 0.22 * _swim + spread)),
			Vector3(s * fear * 0.6, 0.02 * _in, 0.08 * _in), size)
	bend("Tail", Vector3(0, sin(time * 3.1) * 0.3 + sin(foot) * 0.3 * _walk, 0), Vector3(0, 0, 0.08 * _in), size)


## The long neck: looks about, slips into the shell, sways when dizzy.
func _neck(delta: float, soft: float, out: float) -> void:
	_next_turn -= delta
	if _next_turn < 0.0:
		_next_turn = randf_range(1.2, 3.6)
		var who := friend(3.0)
		# yaw, pitch, how long the neck is
		_look_goal = Vector3(randf_range(-0.8, 0.8), randf_range(-0.1, 0.25), randf_range(0.0, 1.0))
		if _doing != Doing.STAND:
			_look_goal *= 0.45
		if who and randf() < 0.6:
			var to := glance(who.position + Vector3(0, 0.9, 0), 0.35)
			_look_goal = Vector3(to.x, to.y * 0.8, 0.8)
	_look = _look.lerp(_look_goal, soft * 0.35)
	var sway := smoothstep(0.0, 0.8, _dizzy)
	var turn := Vector3(-_look.y * 0.45 - 0.08 * _look.z + cos(time * 8.0) * 0.16 * sway - 0.12 * _swim, _look.x * 0.5 + sin(time * 8.0) * 0.25 * sway, 0) * out
	var long := lerpf(0.35, 1.0 + 0.38 * _look.z, out)
	bend("Neck", turn, Vector3(0, -0.02 * _in, -0.20 * _in), Vector3(lerpf(0.55, 1.0, out), lerpf(0.55, 1.0, out), long))
	var thick := lerpf(0.55, 1.0, out)
	var small := lerpf(0.62, 1.0, out)
	bend("Head", Vector3(-_look.y * 0.5 + 0.08 * _look.z + sin(time * 8.0 + 1.0) * 0.18 * sway + sin(time * 1.4) * 0.03, _look.x * 0.5, cos(time * 8.0) * 0.28 * sway + sin(time * 0.8) * 0.05) * out,
		Vector3.ZERO, Vector3(small / thick, small / thick, small / long))
	_stars.visible = sway > 0.05
	if _stars.visible:
		_stars.global_position = _parts["Head"].global_position + Vector3(0, 0.30, 0)
		_stars.rotation = Vector3(0.15 * sin(time * 3.0), time * 5.0, 0)
		_stars.scale = Vector3.ONE * sway
