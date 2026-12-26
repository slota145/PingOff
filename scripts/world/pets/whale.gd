extends SeaPet
## A baby whale in the water of the bay: swims round, rests with its face to the player, makes a fountain, waves its tail.
## Tapped: a great jump out of the water.

const NEED := 0.72
const NOSE := 0.80
const TAIL := 0.85
## Its favourite water, well seen by the player, and all of it (x, z).
const HOME := Rect2(2.6, 1.7, 2.7, 1.6)
const ALL := Rect2(0.6, 0.2, 7.0, 3.9)
## How high the middle of the body is over the water.
const FLOAT := 0.10
const CROUCH := 0.28
const AIR := 1.15
const AFTER := 0.75

enum Doing { SWIM, REST, JUMP }

var _doing := Doing.REST
var _left := 2.0
var _spout := 0.0
var _next_drops := 0.0
var _wave := 0.0
var _jump := 0.0
var _from := Vector3.ZERO
var _to := Vector3.ZERO
var _roll := 0.0
var _speed_now := 0.0
var _face := 0.0


func setup() -> void:
	super()
	swimmer = true
	radius = 0.6
	tall = 0.75
	hub = Vector3(0, 0.42, -0.15)
	position = free_water(HOME, NEED)
	rotation.y = randf_range(-0.7, 0.7)
	_parts["Fountain"].hide()
	_pose(0.0)


func arrive(from: Vector3) -> void:
	super(from)
	_leap.tween_callback(func() -> void:
		wet(position, 70, 5.5, -4.0)
		_start_spout())


func live(delta: float) -> void:
	if moved_out(NEED):
		return
	if _doing == Doing.JUMP:
		_fly(delta)
	else:
		_swim_about(delta)
		keep_clear(delta, NEED, NOSE, TAIL)
	if unseen:
		return
	_fountain(delta)
	_pose(delta)


func _process(delta: float) -> void:
	super(delta)
	if leaping():
		_pose(delta)


func _swim_about(delta: float) -> void:
	_left -= delta
	if _doing == Doing.SWIM:
		if swim(delta, 0.62 if under < 0.3 else 1.1, 0.95, NOSE, TAIL) or _left < 0.0:
			_doing = Doing.REST
			_left = randf_range(4.0, 8.0)
			_face = [-1.0, 1.0].pick_random() * randf_range(0.35, 0.8)
			if quiet() or unseen:
				return
			if randf() < 0.5:
				_start_spout()
			elif randf() < 0.7:
				_wave = 2.6
		_speed_now = lerpf(_speed_now, 1.0, 1.0 - exp(-2.0 * delta))
		return
	_speed_now = lerpf(_speed_now, 0.0, 1.0 - exp(-1.5 * delta))
	# rests with its face to the player, or to a penguin on the ice
	var who := friend(3.4)
	var there := to_player() + _face
	if who and who.on_ground() and _left > 2.5:
		there = clampf(atan2(who.position.x - position.x, who.position.z - position.z), -1.3, 1.3)
	turn_to(there, delta, 0.8)
	if _left < 0.0 or under > 0.5:
		_doing = Doing.SWIM
		_left = 14.0
		swim_to(free_water(HOME if randf() < 0.65 or _crowded() else ALL, NEED + 0.08), NEED)


## Penguins are swimming: the pool is theirs.
func _crowded() -> bool:
	return enclosure.residents.any(func(who: Resident) -> bool: return who.swimming())


# --- its numbers ---

func play() -> void:
	joy = 3.0
	if _doing == Doing.JUMP or leaping():  # in the middle of a jump: a roll in the air too
		_roll += TAU
		return
	_doing = Doing.JUMP
	_jump = 0.0
	under = 0.0
	_wave = 0.0
	_from = position
	_to = position
	# straight on when there is water enough, else where there is most of it
	for angle: float in [0.0, 0.5, -0.5, 1.0, -1.0, 1.6, -1.6, 2.4, -2.4]:
		var to := position + global_basis.z.rotated(Vector3.UP, angle) * 1.5
		if sea.room(to) > NEED and sea.room(position.lerp(to, 0.5)) > 0.55 and _free(to):
			_to = to
			break


func _free(there: Vector3) -> bool:
	return enclosure.pets.all(func(pet: Pet) -> bool: return pet == self or pet.position.distance_to(there) > 1.1) \
		and enclosure.residents.all(func(who: Resident) -> bool: return who.position.distance_to(there) > 1.2)


func _fly(delta: float) -> void:
	var before := _jump
	_jump += delta
	if _to != _from:
		turn_to(atan2(_to.x - _from.x, _to.z - _from.z), delta, 6.0)
	var t := clampf((_jump - CROUCH) / AIR, 0.0, 1.0)
	position = _from.lerp(_to, t)
	position.y = sea.water + 4.0 * t * (1.0 - t) * 1.75
	if before < CROUCH and _jump >= CROUCH:
		wet(position + global_basis.z * 0.4, 45, 4.6, -5.0)
		sound("jump", -10.0, 0.7)
		admire()
	if before < CROUCH + AIR and _jump >= CROUCH + AIR:
		wet(position, 80, 6.0, -3.0)
		wet(position + global_basis.z * 0.5, 40, 4.5, -20.0)
	if _jump > CROUCH + AIR + AFTER:
		_doing = Doing.REST
		_left = 5.0
		_face = [-1.0, 1.0].pick_random() * randf_range(0.35, 0.8)
		if not enclosure.egg.active:
			_start_spout()


func _start_spout() -> void:
	_spout = 2.2
	_next_drops = 0.0
	sound("shower", -13.0, 1.15)


func _fountain(delta: float) -> void:
	var jet := _parts["Fountain"]
	jet.visible = _spout > 0.0 and under < 0.2
	if _spout <= 0.0:
		return
	_spout -= delta
	var high := smoothstep(0.0, 0.25, 2.2 - _spout) * smoothstep(0.0, 0.35, _spout)
	jet.scale = Vector3(0.75 + 0.35 * high + sin(time * 23.0) * 0.05, maxf(0.02, high * (1.12 + sin(time * 17.0) * 0.12)), 0.75 + 0.35 * high + cos(time * 21.0) * 0.05)
	_next_drops -= delta
	if _next_drops <= 0.0 and _spout > 0.5:
		_next_drops = 0.45
		enclosure.drops(jet.global_position + Vector3(0, 0.45, 0), 9, 30.0, 2.6)


func _pose(delta: float) -> void:
	blink(delta)
	_wave = maxf(0.0, _wave - delta)
	var beat := time * lerpf(1.7, 3.4, _speed_now)
	var pitch := sin(time * 1.1) * 0.035 * (1.0 + _speed_now) - 0.20 * (1.0 - _speed_now)  # resting it looks up to the player
	var lift := FLOAT + sin(time * 1.3) * 0.035 - under * 1.35
	var squash := 1.0 + sin(time * 1.9) * 0.012
	var flap := 0.0
	var tail := sin(beat) * lerpf(0.10, 0.26, _speed_now)
	var fluke := sin(beat - 1.1) * lerpf(0.12, 0.34, _speed_now)
	var sway := 0.0
	if _doing == Doing.JUMP:
		var t := clampf((_jump - CROUCH) / AIR, 0.0, 1.0)
		if _jump < CROUCH:
			var down := smoothstep(0.0, CROUCH, _jump)
			lift = FLOAT - 0.35 * down
			pitch = -0.75 * down
			squash = 1.0 - 0.10 * down
		elif t < 1.0:
			pitch = lerpf(-0.95, 1.0, smoothstep(0.0, 1.0, t))
			lift = FLOAT - 0.35
			squash = 1.0 + 0.10 * sin(t * PI)
			flap = sin(time * 20.0) * 0.5 - 0.4
			tail = lerpf(-0.5, 0.5, t) + sin(time * 14.0) * 0.15
			fluke = sin(time * 14.0 - 1.0) * 0.3
		else:
			var back := smoothstep(0.0, AFTER, _jump - CROUCH - AIR)
			lift = FLOAT - 0.35 - sin(back * PI) * 0.75 + 0.35 * back
			pitch = lerpf(1.0, 0.0, back)
	elif leaping():
		pitch = 0.3
		flap = sin(time * 20.0) * 0.5
	if _wave > 0.0:  # hello with the tail
		var up := smoothstep(0.0, 0.4, _wave) * smoothstep(0.0, 0.5, 2.6 - _wave)
		tail += 0.55 * up
		fluke += 0.15 * up
		sway = sin(_wave * 7.0) * 0.55 * up
		pitch += 0.12 * up
	if _roll > 0.0:
		_roll = maxf(0.0, _roll - delta * 9.0)
	var pose := Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, sin(time * 0.9) * 0.04 + _roll)
	hold(pose.scaled_local(Vector3(1.0 / sqrt(squash), 1.0 / sqrt(squash), squash)), Vector3(0, lift, 0))
	bend("Tail", Vector3(tail, sway * 0.6, 0))
	bend("Fluke", Vector3(fluke, sway * 0.5, sway * 0.7))
	var paddle := sin(time * 1.5) * 0.14 + flap
	bend("FlipperL", Vector3(sin(time * 1.2) * 0.1, 0, paddle))
	bend("FlipperR", Vector3(sin(time * 1.2) * 0.1, 0, -paddle))
