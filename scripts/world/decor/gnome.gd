extends DecorPiece
## The garden gnome. It stands quite still, but as soon as nobody looks it moves... and a tap wakes it for a moment.

var _body: Node3D
var _head: Node3D
var _fish: Node3D
var _eyes: Node3D
var _alive := 0.0
var _stir := 4.0
var _eyes_rest := Vector3.ONE
var _fish_rest := Vector3.ZERO
var _turn := 0.0


func setup() -> void:
	wide = 0.5
	tall = 1.3
	feet = [Vector3(0, 0, 0.35)]
	_body = node("Body")
	_head = node("Head")
	_fish = node("Fish")
	_eyes = node("Eyes")
	_eyes_rest = _eyes.scale
	_fish_rest = _fish.position


func live(delta: float) -> void:
	if _alive > 0.0:
		_alive -= delta
		var t := 3.0 - _alive
		var much := smoothstep(0.0, 0.2, t) * smoothstep(3.0, 2.8, t)
		_body.rotation = Vector3(0, sin(t * 6.0) * 0.5 * much, sin(t * 12.0) * 0.12 * much)
		_body.scale = Vector3(1.0 - 0.06 * much * sin(t * 12.0), 1.0 + 0.10 * much * sin(t * 12.0), 1.0)
		_head.rotation = Vector3(0, -sin(t * 6.0) * 0.6 * much, sin(t * 6.0) * 0.16 * much)
		_fish.position = _fish_rest + Vector3(0, absf(sin(t * 6.0)) * 0.42 * much, 0.10 * much)
		_fish.rotation.z = sin(t * 9.0) * 0.8 * much
		_blink(t > 2.0 and t < 2.35)  # a wink before it turns to stone again
		if _alive <= 0.0:
			Sounds.play(self, "click", -10.0, 0.7)
			_still()
		return
	_stir -= delta
	var looked := enclosure.residents.any(func(who: Resident) -> bool:
		if not is_instance_valid(who) or who.position.distance_to(home) > 4.5:
			return false
		var to := home - who.position
		return Vector2(sin(who.rotation.y), cos(who.rotation.y)).dot(Vector2(to.x, to.z).normalized()) > 0.4) if _stir < 0.6 else false
	if _stir < 0.0:
		if looked:  # caught: stiff as before
			_stir = 1.5
		elif _stir < -1.8:
			_stir = randf_range(3.0, 7.0)
		if _stir < 0.0:
			_turn = sin(-_stir / 1.8 * TAU) * 0.8
			_blink(_stir > -1.0 and _stir < -0.85)
		else:
			_turn = 0.0
	_head.rotation.y = lerp_angle(_head.rotation.y, _turn, 1.0 - exp(-16.0 * delta))


func _blink(shut: bool) -> void:
	_eyes.scale = _eyes_rest * Vector3(1, 0.12 if shut else 1.0, 1)


func _still() -> void:
	_body.rotation = Vector3.ZERO
	_body.scale = Vector3.ONE
	_head.rotation = Vector3.ZERO
	_fish.position = _fish_rest
	_fish.rotation = Vector3.ZERO
	_turn = 0.0
	_blink(false)


func rest() -> void:
	_alive = 0.0
	_still()


func play() -> void:
	_alive = 3.0
	Sounds.play(self, "power", -10.0, 1.5)
	Sounds.play(self, "boing", -12.0, 1.5)
	for i in 5:
		twinkle(Vector3(randf_range(-0.5, 0.5), randf_range(0.3, 1.4), 0.45), 0.13)
	# they turn round, but too late: it stands as if nothing had happened
	for who in decor.friends(home, 3, 7.0):
		take(who)
		who.steps.append({"face": toward(who.position) + PI * 0.8})
		who.steps.append({"wait": 2.4 + randf() * 0.3, "eyes": "happy"})
		who.steps.append({"face": toward(who.position)})
		who.steps.append({"wait": 0.6})
		who.steps.append({"trick": ["wobble", "scratch"].pick_random()})
		let_go(who)


func visit() -> void:
	_stir = 0.0
