extends SeaPet
## The walrus: shuffles over the snow, claps its flippers, whistles with its tusks up, naps.
## Tapped: sits up and drums on its belly, and the penguins near it dance.

const DRUM := 4.4
## The rhythm: seconds of the hits in a bar.
const BAR := 0.96
const HITS: Array[float] = [0.0, 0.24, 0.36, 0.48, 0.72]
const WALK := 0.42

enum Doing { STAND, WALK, CLAP, WHISTLE, NAP, DRUM }

var _doing := Doing.STAND
var _left := 2.0
var _steps := 0.0
var _walk := 0.0
## Sitting up: 0..1. The head up: 0..1. Asleep: 0..1.
var _up := 0.0
var _high := 0.0
var _sleep := 0.0
var _face := 0.0
var _drum := 0.0
var _hit := 0
## How hard each flipper has just hit the belly.
var _slap := Vector2.ZERO
var _look := Vector2.ZERO
var _look_goal := Vector2.ZERO
var _next_turn := 0.0


func setup() -> void:
	super()
	radius = 0.5
	tall = 0.7
	hub = Vector3(0, 0.10, -0.26)
	position = _roomy(enclosure.map.random_place(0))
	rotation.y = randf_range(-0.6, 0.6)
	_pose(0.0)


## A place on this land with room for all of it, away from the others.
func _roomy(near: Vector3, reach := 4.0) -> Vector3:
	var map := enclosure.map
	var land := map.land_at(near)
	var best := near
	var most := -INF
	for i in 10:
		var there := map.random_place(land)
		if there.distance_to(near) > reach or (enclosure.egg != null and enclosure.egg.active and enclosure.egg.blocks(there)):
			continue
		var gap := 0.0
		for angle: float in [0.0, PI / 2.0, PI, -PI / 2.0]:
			gap += 0.6 if map.is_free(there + Vector3(sin(angle), 0, cos(angle)) * 0.6) else 0.0
		var others := 3.0
		for who in enclosure.residents:
			others = minf(others, who.position.distance_to(there))
		for pet in enclosure.pets:
			if pet != self:
				others = minf(others, pet.position.distance_to(there))
		if gap + others > most:
			most = gap + others
			best = there
	return best


func _process(delta: float) -> void:
	super(delta)
	if leaping() and not unseen:
		_pose(delta)


func live(delta: float) -> void:
	_left -= delta
	match _doing:
		Doing.WALK:
			var push := maxf(0.0, sin(_steps * 9.0 + 0.6))
			_steps += delta * 0.62
			step(delta * (0.35 + 1.3 * push))
			if not going() or _left < 0.0:
				_pause(randf_range(2.0, 4.5))
		Doing.DRUM:
			turn_to(_open_angle(to_player()), delta, 3.0)
			_play_drum(delta)
		_:
			if _doing != Doing.NAP:
				turn_to(_open_angle(to_player() + _face), delta, 0.9)
			if _left < 0.0:
				_plan()
	if _doing == Doing.NAP and quiet():
		_left = minf(_left, 1.0)
	give_way(delta, 0.85)
	if not unseen:
		_pose(delta)


## This way round if its tail is over the snow then; else as it lies.
func _open_angle(angle: float) -> float:
	var back := position - Vector3(sin(angle), 0, cos(angle)) * 0.55
	return angle if enclosure.map.is_free(back) else rotation.y


func _pause(seconds: float) -> void:
	_doing = Doing.STAND
	_left = seconds
	_way = PackedVector3Array()
	_face = randf_range(-0.7, 0.7)


func _plan() -> void:
	var luck := randf()
	if _doing != Doing.STAND:
		_pause(randf_range(1.5, 3.0))
	elif luck < 0.45:
		var there := _roomy(position, 3.2)
		if there.distance_to(position) > 0.5:
			_doing = Doing.WALK
			_left = 14.0
			walk(enclosure.map.way(position, there), WALK)
	elif quiet():
		_pause(3.0)
	elif luck < 0.65:
		_doing = Doing.CLAP
		_left = 1.9
	elif luck < 0.83:
		_doing = Doing.WHISTLE
		_left = 2.0
		sound("whistle", -19.0, 0.75)
	else:
		_doing = Doing.NAP
		_left = randf_range(6.0, 11.0)


func leap(to: Vector3, seconds := 0.8) -> void:
	_pause(2.5)
	super(to, seconds)


# --- its number ---

func play() -> void:
	joy = DRUM
	_drum = 0.0
	_hit = 0
	if leaping():
		return
	_way = PackedVector3Array()
	_doing = Doing.DRUM
	_left = DRUM
	admire(5.0, true)


func _play_drum(delta: float) -> void:
	_drum += delta
	if _left < 0.0:
		_pause(3.0)
		return
	var at := _drum - 0.45  # first it sits up
	if at < 0.0 or _left < 0.35:
		return
	var next := floorf(_hit / float(HITS.size())) * BAR + HITS[_hit % HITS.size()]
	if at < next:
		return
	var right := _hit % 2 == 1
	_slap[int(right)] = 1.0
	var strong := _hit % HITS.size() == 0
	_hit += 1
	sound("egg_land", -11.0 if strong else -16.0, 1.25 if strong else 1.75 if right else 1.55)
	if strong and not unseen:
		Puff.burst(enclosure, global_position + global_basis.x * [-0.38, 0.38].pick_random() + Vector3(0, 0.55, 0), 5, 35.0, 2.4, Toys.NOTES.pick_random(), 0.05, 0.9)


func _pose(delta: float) -> void:
	blink(delta)
	var soft := 1.0 - exp(-7.0 * delta) if delta > 0.0 else 1.0
	_walk = lerpf(_walk, 1.0 if _doing == Doing.WALK and going() else 0.0, soft)
	_up = lerpf(_up, 1.0 if _doing == Doing.DRUM else 0.45 if _doing == Doing.CLAP else 0.0, soft)
	_high = lerpf(_high, 1.0 if _doing == Doing.WHISTLE else 0.0, soft * 0.8)
	_sleep = lerpf(_sleep, 1.0 if _doing == Doing.NAP and _left > 0.5 else 0.0, soft * 0.4)
	_slap = _slap.move_toward(Vector2.ZERO, delta * 6.5)
	var foot := _steps * 9.0
	var heave := maxf(0.0, sin(foot)) * _walk
	var breath := 1.0 + sin(time * lerpf(2.0, 1.2, _sleep)) * lerpf(0.012, 0.028, _sleep)
	var pitch := -0.56 * _up - 0.10 * heave + 0.05 * _sleep
	hold(Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, sin(foot * 0.5) * 0.05 * _walk + sin(time * 13.0) * 0.012 * _up), Vector3(0, 0.10 + 0.03 * heave - 0.045 * _up, -0.26))
	var jelly := (_slap.x + _slap.y) * 0.035  # the belly wobbles
	bend("Body", Vector3.ZERO, Vector3.ZERO, Vector3(breath + jelly, breath - jelly * 0.6, 1.0 - jelly + 0.04 * sin(foot) * _walk))
	_next_turn -= delta
	if _next_turn < 0.0:
		_next_turn = randf_range(1.0, 3.2)
		var who := friend(3.4)
		_look_goal = glance(who.position + Vector3(0, 1.0, 0), 0.6, 0.8) if who and randf() < 0.6 else Vector2(randf_range(-0.6, 0.6), randf_range(-0.1, 0.25))
	_look = _look.lerp(_look_goal * (1.0 - _sleep) * (1.0 - _high) * (1.0 - _up * 0.7), soft * 0.4)
	var nod := sin(maxf(0.0, _drum - 0.45) / BAR * TAU) * 0.10 * _up
	bend("Head", Vector3(-_look.y * 0.5 - 0.50 * _high + 0.30 * _up + 0.22 * _sleep + nod + 0.08 * heave, _look.x * 0.75, sin(time * 1.1) * 0.05 + sin(time * 6.0) * 0.07 * _high + sin(maxf(0.0, _drum - 0.45) / BAR * PI) * 0.16 * _up))
	var pucker := 1.0 + 0.10 * _high * (1.0 + sin(time * 24.0) * 0.4) + sin(time * 1.2) * 0.02 * _sleep
	bend("Muzzle", Vector3(0, 0, sin(time * 17.0) * 0.03 * _up), Vector3.ZERO, Vector3(2.0 - pucker, 1.0, pucker))
	if _sleep > 0.05 and joy <= 0.0:  # the eyes closed
		for eye in _eyes:
			eye.scale = Vector3(1, minf(eye.scale.y, maxf(0.06, 1.0 - _sleep * 1.1)), 1)
	# flippers: walking, clapping in front of the chest, drumming on the belly
	var clap := (0.5 + 0.5 * cos(time * 15.0)) if _doing == Doing.CLAP else 0.0
	for s: float in [1.0, -1.0]:
		var hit := _slap.x if s > 0.0 else _slap.y
		var stride := sin(foot + 0.6) * 0.30 * _walk
		var forward := Vector3(-0.25, -s * 0.72, s * 0.12)
		var drum := Vector3(-0.30 + 0.36 * hit, -s * (0.62 + 0.42 * hit), s * 0.30 * (1.0 - hit))
		var goal := Vector3(0, s * stride, s * (heave * 0.10 + 0.05 * sin(time * 1.5) - 0.04))
		if _doing == Doing.CLAP:
			goal = forward + Vector3(0, s * 0.62 * clap, 0)
		elif _doing == Doing.DRUM:
			goal = drum
		bend("Flipper" + ("L" if s > 0.0 else "R"), goal.lerp(Vector3(0, s * stride, 0), 0.0 if _doing in [Doing.CLAP, Doing.DRUM] else 1.0 - _up))
		bend("Hind" + ("L" if s > 0.0 else "R"), Vector3(maxf(0.0, sin(time * 2.0 + s)) * 0.10 + 0.55 * _up + 0.25 * heave, s * sin(time * 1.3) * 0.08, 0))
