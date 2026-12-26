extends DecorPiece
## Waves its arms, turns its head, its scarf dances; penguins throw snowballs at it.

const WAVE := 3.0

var _head: Node3D
var _tail: Node3D
var _arms: Array[Node3D] = []
var _fun := 0.0


func setup() -> void:
	wide = 0.85
	tall = 1.65
	feet = [Vector3(0, 0, 0.55)]
	_head = node("Head")
	_tail = node("ScarfTail")
	_arms = [node("ArmL"), node("ArmR")]


func live(delta: float) -> void:
	_fun = maxf(0.0, _fun - delta)
	var much := smoothstep(0.0, 0.5, _fun)
	_head.rotation = Vector3(-0.05 * much, sin(time * 0.5) * 0.22 * (1.0 - much) + sin(time * 5.0) * 0.45 * much, sin(time * 0.8) * 0.04 + sin(time * 7.0) * 0.10 * much)
	_tail.rotation = Vector3(-0.05 - 0.05 * sin(time * 1.6) - much * (0.45 + 0.25 * sin(time * 9.0)), 0, sin(time * 1.3) * 0.06 + sin(time * 8.0) * 0.40 * much)
	for i in 2:
		var side := 1.0 if i == 0 else -1.0
		_arms[i].rotation.z = side * (sin(time * 1.2 + i) * 0.05 + much * (0.30 + 0.42 * sin(time * 11.0 + i * 1.2)))


func play() -> void:
	_fun = WAVE
	Sounds.play(self, "boing", -12.0, 1.25)
	var throwers := decor.friends(home, 2, 8.5)
	for i in throwers.size():
		_throw(throwers[i], i * 0.45)
	if throwers.is_empty():
		Puff.burst(decor, home + Vector3(0, 1.3, 0), 20, 60.0, 2.6, Color.WHITE, 0.05)


func visit() -> void:
	var guest := decor.friends(home, 1, 6.0)
	if not guest.is_empty():
		_throw(guest[0], 0.0)


func _throw(who: Resident, after: float) -> void:
	take(who)
	who.steps.append({"face": toward(who.position)})
	who.steps.append({"wait": 0.1 + after, "eyes": "happy"})
	who.steps.append({"act": func(t: float, _delta: float) -> bool:  # the wings swing back and forward
		who.wings = 0.9 * sin(minf(t / 0.35, 1.0) * PI)
		return t >= 0.35})
	who.steps.append({"call": func() -> void:
		who.wings = 0.0
		_ball(who.position + Vector3(0, who.tall() * 0.6, 0))})
	who.steps.append({"wait": 0.5, "eyes": "happy"})
	who.steps.append({"trick": "hop"})
	let_go(who)


func _ball(from: Vector3) -> void:
	var ball := MeshInstance3D.new()
	ball.mesh = Puff.ball(Color("#f4faff"), 0.12)
	ball.position = from
	decor.add_child(ball)
	Sounds.play(self, "jump", -14.0, 1.6)
	var side := 0.18 * signf(from.x - home.x)
	var to := home + Vector3(side, randf_range(0.6, 0.95), 0.45)
	var high := 0.5 + from.distance_to(to) * 0.12
	var fly := ball.create_tween()
	fly.tween_method(func(t: float) -> void: ball.position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * high, 0.0, 1.0, 0.25 + from.distance_to(to) * 0.06)
	fly.tween_callback(func() -> void:
		Puff.burst(decor, to, 16, 70.0, 2.4, Color.WHITE, 0.055)
		Sounds.play(self, "egg_land", -16.0, 1.9)
		_fun = maxf(_fun, 1.4)
		ball.queue_free())
