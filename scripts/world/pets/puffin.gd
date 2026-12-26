extends SeaPet
## The puffin: waddles about quickly, flies rounds over the bay and sits down on a fence post, on the igloo or on the snow.
## Tapped: takes off with a fish in its beak and flies a loop. While it flies and sits up there, nobody is in its way (swimmer).

## Tops of posts that stand in every bay, and of the igloo (tools/blender/enclosure.py).
const PERCHES: Array[Vector3] = [Vector3(-3.42, 0.92, -4.29), Vector3(-2.21, 0.78, -4.44), Vector3(-0.88, 0.78, -4.48), Vector3(0.99, 0.78, 4.49), Vector3(4.6, 1.5, -2.4)]
const LOOP := 0.85

enum Doing { STAND, WALK, FLY, PERCH }

var _doing := Doing.STAND
var _left := 2.0
var _path: Curve3D
var _long := 0.0
var _gone := 0.0
var _pace := 0.0
var _goal := Vector3.ZERO
var _loops := 0
## Up in the air: 0 = on its feet .. 1 = lying on its wings.
var _air := 0.0
var _bank := 0.0
var _steps := 0.0
var _walk := 0.0
var _look := Vector2.ZERO
var _look_goal := Vector2.ZERO
var _next_turn := 0.0
var _hop := 0.0
var _flap := 0.0
var _preen := 0.0
var _clap := 0.0
## Whether an egg was being opened in the last frame of flying.
var _egg_on := false


func setup() -> void:
	super()
	radius = 0.24
	tall = 0.7
	hub = Vector3(0, 0.27, 0)
	position = _free_place()
	rotation.y = randf_range(-0.8, 0.8)
	_pose(0.0)


## Somewhere on the snow with nobody on it, rather far from the middle of things.
func _free_place() -> Vector3:
	var best := position
	var most := -INF
	for i in 8:
		var there := enclosure.map.random_place(randi() % enclosure.map.banks.size())
		if (enclosure.egg != null and enclosure.egg.active and enclosure.egg.blocks(there)) or absf(there.x) > 9.0:
			continue
		if enclosure.care != null and is_instance_valid(enclosure.care.who) and there.distance_to(enclosure.care.who.position) < 2.6:
			continue
		var gap := 3.0
		for who in enclosure.residents:
			gap = minf(gap, who.position.distance_to(there))
		for pet in enclosure.pets:
			if pet != self:
				gap = minf(gap, pet.position.distance_to(there))
		if gap > most:
			most = gap
			best = there
	return best if most > -INF else enclosure.map.free_near(Vector3(5.0, 0, 0.5))


func live(delta: float) -> void:
	_left -= delta
	match _doing:
		Doing.STAND:
			_stand(delta)
		Doing.WALK:
			_steps += step(delta)
			if not going() or _left < 0.0:
				_rest(randf_range(1.5, 4.5))
		Doing.FLY:
			_fly(delta)
		Doing.PERCH:
			rotation.y = lerp_angle(rotation.y, _bank, 1.0 - exp(-4.0 * delta))
			if _left < 0.0 and not quiet():
				_take_off(randf() < 0.4)
	if _doing in [Doing.STAND, Doing.WALK]:
		give_way(delta, 0.62)
		var who := friend(0.95)
		if who and who.walking() and float(who.steps[0].get("speed", 1.0)) > 1.6:  # somebody runs right at it
			_take_off(false, _free_place())
	if not unseen:
		_pose(delta)


func _rest(seconds: float) -> void:
	_doing = Doing.STAND
	_left = seconds
	_way = PackedVector3Array()


func _stand(_delta: float) -> void:
	if _left > 0.0:
		return
	var luck := randf()
	if quiet():
		_rest(randf_range(2.0, 4.0))
	elif luck < 0.22:
		_take_off(true)
	elif luck < 0.38:
		_take_off(false, PERCHES.pick_random())
	elif luck < 0.80:
		_doing = Doing.WALK
		_left = 6.0
		var there := enclosure.map.free_near(position + Vector3(randf_range(-2.4, 2.4), 0, randf_range(-1.6, 1.6)))
		if enclosure.map.land_at(there) == enclosure.map.land_at(position):
			go(there, 1.15)
	else:
		[func() -> void: _hop = 1.0, func() -> void: _flap = 1.2, func() -> void: _preen = 2.2, func() -> void: _clap = 1.0].pick_random().call()
		_rest(randf_range(2.0, 3.5))


# --- flying ---

## Everything that moves it to another place is a flight (base class: making room for the egg and the care, coming out of the egg).
func leap(to: Vector3, _seconds := 0.8) -> void:
	_take_off(false, to)


func arrive(from: Vector3) -> void:
	var home := position
	position = from + Vector3(0, 0.6, 0)
	_take_off(true, home)


## Flies there: straight in a high arc, or round the bay first. loop = heels over head in the middle.
func _take_off(round_: bool, to := Vector3.INF, loop := false) -> void:
	if to == Vector3.INF:
		to = PERCHES.pick_random() if randf() < 0.6 and enclosure.map.bay >= 0 else _free_place()
		if _taken(to):
			to = _free_place()
	_goal = to
	swimmer = true
	_way = PackedVector3Array()
	_preen = 0.0
	var from := position
	var ahead := global_basis.z.slide(Vector3.UP).normalized()
	var points := PackedVector3Array([from])
	_loops = 0
	if loop:
		# a wide turn into the loop, seen from the side: along the screen
		var side := -1.0 if from.x > 1.0 else 1.0
		var foot := Vector3(clampf(from.x + side * 1.6, -4.5, 5.0), 2.15, clampf(from.z * 0.6, -1.2, 1.6))
		points.append(from.lerp(foot, 0.35) + Vector3(0, 0.7, 0))
		_loops = 1
		for i in 9:
			var a := i * TAU / 8.0
			points.append(foot + Vector3(side * (sin(a) * LOOP + i * 0.09), (1.0 - cos(a)) * LOOP * 0.8, i * 0.03))
		points.append(foot + Vector3(side * 1.9, 0.15, 0.3))
	elif not round_:
		var high := clampf(from.distance_to(to) * 1.1, 0.9, 2.1)  # over the heads of the penguins
		points.append(from.lerp(to, 0.25) + Vector3(0, high * 0.8, 0))
		points.append(from.lerp(to, 0.65) + Vector3(0, high, 0))
	else:
		points.append(from + ahead * 0.8 + Vector3(0, 0.8, 0))
	if round_:
		# round the middle of the bay, the way it already looks
		var middle := Vector3(0.6, 2.2, -0.2)
		var spin := 1.0 if (from - middle).cross(ahead).y > 0.0 else -1.0
		var start := atan2(from.x - middle.x, from.z - middle.z)
		var end := atan2(to.x - middle.x, to.z - middle.z)
		var turn := spin * (fposmod((end - start) * spin, TAU) + (TAU if fposmod((end - start) * spin, TAU) < 2.4 else 0.0))
		var count := maxi(4, int(absf(turn) / 0.7))
		for i in range(1, count):
			var a := start + turn * i / count
			points.append(middle + Vector3(sin(a) * 4.3, sin(i * 1.7) * 0.25, cos(a) * 2.6))
	if loop or round_:
		points.append(points[-1].lerp(to, 0.6) + Vector3(0, 0.75, 0))
	points.append(to + Vector3(0, 0.22, 0) + (to - points[-1]).slide(Vector3.UP).limit_length(0.12) * -1.0)
	points.append(to)
	_path = Curve3D.new()
	_path.bake_interval = 0.08
	for i in points.size():
		var before := points[maxi(i - 1, 0)]
		var after := points[mini(i + 1, points.size() - 1)]
		var along := (after - before) / 6.0
		_path.add_point(points[i], -along, along)
	_long = _path.get_baked_length()
	_gone = 0.0
	_pace = clampf(_pace, 1.0, 3.6) if _doing == Doing.FLY else 1.0
	_doing = Doing.FLY
	sound("glide", -20.0, 1.7)
	if not unseen and from.y < 0.3:
		Puff.burst(enclosure, from + Vector3(0, 0.05, 0), 8, 70.0, 1.6, Color.WHITE, 0.04, 0.6)


func _taken(there: Vector3) -> bool:
	return enclosure.pets.any(func(pet: Pet) -> bool: return pet != self and pet.position.distance_to(there) < 0.6) \
		or (enclosure.egg.active and enclosure.egg.blocks(there))


func _fly(delta: float) -> void:
	if enclosure.egg.active != _egg_on:
		_egg_on = enclosure.egg.active
		if _egg_on:  # no more tricks in front of the egg
			_take_off(false, _free_place())
	var left := _long - _gone
	_pace = move_toward(_pace, clampf(left * 1.9, 0.7, 3.6), delta * (4.0 if left > 1.6 else 9.0))
	_gone += _pace * delta
	if _gone >= _long:
		_land()
		return
	var was := global_basis
	var here := _path.sample_baked(_gone, true)
	var way := _path.sample_baked(minf(_gone + 0.12, _long), true) - here
	position = here
	if way.length() < 0.01:
		return
	way = way.normalized()
	# its back stays where it was, turning only as much as it has to; without a loop it slowly comes up again
	var up := was.y
	if _loops == 0 or _gone > _long * 0.8 or _gone < 1.0:
		up = up.lerp(Vector3.UP, 1.0 - exp(-7.0 * delta))
	if left < 1.2:  # comes down on its feet
		way = (way.slide(Vector3.UP) * 1.0 + was.z.slide(Vector3.UP) * 0.5 + Vector3(0, 0.05, 0)).normalized() if way.slide(Vector3.UP).length() > 0.05 else was.z.slide(Vector3.UP).normalized()
		up = Vector3.UP
	var side := up.cross(way)
	if side.length() < 0.05:
		side = was.x
	side = side.normalized()
	var next := Basis(side, way.cross(side).normalized(), way)
	_bank = lerpf(_bank, clampf(-was.z.signed_angle_to(way, Vector3.UP) / maxf(delta, 0.001) * 0.30, -0.8, 0.8) if absf(way.y) < 0.6 else 0.0, 1.0 - exp(-6.0 * delta))
	basis = next.orthonormalized()


func _land() -> void:
	position = _goal
	rotation = Vector3(0, atan2(global_basis.z.x, global_basis.z.z), 0)
	_bank = randf_range(-0.5, 0.5)
	_parts["Fish"].scale = Vector3.ONE * 0.001
	if _joyful:
		_joyful = false
		_clap = 1.0
		sound("munch", -10.0, 1.5)
	if _goal.y > 0.35 and not enclosure.map.is_free(_goal):
		_doing = Doing.PERCH
		_left = randf_range(5.0, 12.0)
		return
	swimmer = false
	_rest(randf_range(1.5, 4.0))
	if not enclosure.map.is_free(position):  # something has been put here in the meantime
		_take_off(false, _free_place())


## The present flight is the one after a tap.
var _joyful := false


func play() -> void:
	joy = 2.5
	_joyful = true
	_parts["Fish"].scale = Vector3.ONE
	_take_off(false, _free_place() if randf() < 0.7 or quiet() else PERCHES.pick_random(), true)
	admire(3.5)


# --- the pose ---

func _pose(delta: float) -> void:
	blink(delta)
	var soft := 1.0 - exp(-8.0 * delta) if delta > 0.0 else 1.0
	var flying := _doing == Doing.FLY
	var landing := flying and _long - _gone < 1.2
	_air = lerpf(_air, 0.0 if not flying or landing else 1.0, soft * (1.4 if landing else 0.8))
	_walk = lerpf(_walk, 1.0 if _doing == Doing.WALK and going() else 0.0, soft)
	for what: String in ["_hop", "_clap"]:
		set(what, maxf(0.0, float(get(what)) - delta * 1.7))
	_flap = maxf(0.0, _flap - delta)
	_preen = maxf(0.0, _preen - delta)
	# waddles with short quick steps
	var foot := _steps * 17.0
	var roll := sin(foot) * 0.20 * _walk
	var up := absf(sin(foot)) * 0.035 * _walk + absf(sin(_hop * PI * 2.0)) * 0.16 * signf(_hop)
	var breath := 1.0 + sin(time * 2.6) * 0.012 + (absf(sin(_hop * PI * 2.0)) - 0.4) * 0.12 * signf(_hop)
	var lean := _air * 1.12 + _walk * 0.10
	var pose := Basis(Vector3.BACK, _bank * _air + roll) * Basis(Vector3.RIGHT, lean)
	hold(pose, Vector3(-roll * 0.05, 0.27 + up + _air * (0.10 + sin(time * 42.0) * 0.02), 0))
	bend("Body", Vector3(_preen_pose() * 0.12, 0, 0), Vector3.ZERO, Vector3(1.0 / sqrt(breath), breath, 1.0 / sqrt(breath)))
	# the head looks about, stays level in the air, bobs while walking
	_next_turn -= delta
	if _next_turn < 0.0:
		_next_turn = randf_range(0.5, 2.2)
		var who := friend(2.8)
		_look_goal = glance(who.position + Vector3(0, 1.0, 0), 0.5, 1.0) if who and randf() < 0.6 else Vector2(randf_range(-0.9, 0.9), randf_range(-0.15, 0.3))
	_look = _look.lerp(_look_goal * (1.0 - _air), minf(1.0, soft * 1.5))
	var preen := _preen_pose()
	bend("Head", Vector3(-lean * 0.85 - _look.y + preen * 0.55 + sin(foot * 2.0) * 0.07 * _walk, _look.x * (1.0 - preen) + preen * 1.35, sin(time * 1.1) * 0.07 - roll * 0.6))
	var chatter := maxf(0.0, sin(time * 34.0)) * 0.32 * signf(_clap) + maxf(0.0, sin(time * 22.0)) * 0.25 * signf(preen)
	bend("Jaw", Vector3(chatter + (0.10 if _joyful else 0.0), 0, 0))
	# wings: folded, or spread and beating fast
	var beat := sin(time * 40.0)
	var spread := clampf(maxf(_air, 0.9 if landing else 0.0) + smoothstep(0.0, 0.25, _flap) * 0.75 + absf(sin(_hop * PI)) * 0.3, 0.0, 1.0)
	var lift := spread * 1.45 + beat * (0.62 * maxf(_air, 0.8 if landing else 0.0) + 0.40 * smoothstep(0.0, 0.25, _flap)) + _walk * 0.18 * (1.0 + sin(foot) * 0.4)
	var size := Vector3.ONE * (1.0 + 0.38 * spread)
	var level := Basis(Vector3.RIGHT, -lean * 0.85 * spread)
	for s: float in [1.0, -1.0]:
		var wing := "WingL" if s > 0.0 else "WingR"
		var rest := _built[wing]
		_parts[wing].transform = Transform3D((level * Basis(Vector3.BACK, lift * s) * rest.basis).scaled_local(size), rest.origin)
		var phase := foot + (0.0 if s > 0.0 else PI)
		bend("FootL" if s > 0.0 else "FootR", Vector3(sin(phase) * 0.65 * _walk + _air * 0.9 - (0.7 if landing else 0.0), 0, 0), Vector3(0, maxf(0.0, cos(phase)) * 0.035 * _walk + _air * 0.05, 0))
	bend("Tail", Vector3(sin(time * 3.0) * 0.08 - _air * 0.25 + sin(time * 18.0) * 0.25 * signf(_clap), sin(foot) * 0.25 * _walk, 0))


func _preen_pose() -> float:
	return smoothstep(0.0, 0.4, _preen) * smoothstep(0.0, 0.4, 2.2 - _preen) if _preen > 0.0 else 0.0
