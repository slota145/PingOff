extends DecorPiece
## Three carved penguins. They blink, and after a tap they sing one after another, then all together.

var _logs: Array[Node3D] = []
var _open: Array[Node3D] = []
var _shut: Array[Node3D] = []
var _jaws: Array[Node3D] = []
var _jaw_rest: Array[Vector3] = []
var _wings: Array[Node3D] = []
var _sings: Array[float] = [0.0, 0.0, 0.0]
var _blinks: Array[float] = [0.0, 0.0, 0.0]
var _next_blink := 1.0
var _song := -1.0
var _step := 0


func setup() -> void:
	wide = 0.55
	tall = 1.65
	feet = [Vector3(0, 0, 0.35)]
	for k in 3:
		_logs.append(node("Log%d" % k))
		_open.append(node("Open%d" % k))
		_shut.append(node("Shut%d" % k))
		_jaws.append(node("Jaw%d" % k))
		_jaw_rest.append(_jaws[k].rotation)
		_shut[k].scale = Vector3.ONE
		_shut[k].hide()
	_wings = [node("WingL"), node("WingR")]


func live(delta: float) -> void:
	_next_blink -= delta
	if _next_blink <= 0.0:
		_next_blink = randf_range(0.7, 2.2)
		_blinks[randi() % 3] = 0.16
	if _song >= 0.0:
		_song += delta
		if _step < 3 and _song > _step * 0.55:
			_sing(_step, [0.75, 1.0, 1.35][_step], -7.0)
			_step += 1
		elif _step == 3 and _song > 2.0:
			_step += 1
			for k in 3:
				_sing(k, [0.75, 1.0, 1.35][k], -11.0)
		elif _step == 4 and _song > 3.0:
			_song = -1.0
	var loudest := 0.0
	for k in 3:
		_sings[k] = maxf(0.0, _sings[k] - delta)
		_blinks[k] = maxf(0.0, _blinks[k] - delta)
		var much := smoothstep(0.0, 0.15, _sings[k])
		loudest = maxf(loudest, much)
		var shut := _blinks[k] > 0.0 or much > 0.5
		_shut[k].visible = shut
		_open[k].visible = not shut
		_jaws[k].rotation.x = _jaw_rest[k].x + 0.55 * much * (0.7 + 0.3 * sin(time * 24.0))
		_logs[k].rotation.y = sin(time * 0.6 + k * 2.0) * 0.06 + sin(time * 7.0) * 0.16 * much
		_logs[k].scale = Vector3(1.0 + 0.05 * much, 1.0 + 0.02 * much * sin(time * 20.0), 1.0 + 0.05 * much)
	for i in 2:
		_wings[i].rotation.z = (1.0 if i == 0 else -1.0) * (0.04 * sin(time * 1.7) + 0.30 * loudest * sin(time * 13.0))


func _sing(k: int, tone: float, loud: float) -> void:
	_sings[k] = 0.75
	Sounds.play(self, "coo", loud, tone)
	note(_logs[k].global_position + Vector3(0.35 if k % 2 else -0.35, 0.25, 0.4))


func rest() -> void:
	_song = -1.0


func play() -> void:
	if _song < 0.0:
		_song = 0.0
		_step = 0
	for who in decor.friends(home, 4, 8.0):  # the choir answers
		take(who)
		who.steps.append({"face": toward(who.position)})
		who.steps.append({"wait": 1.7, "eyes": "happy"})
		who.steps.append({"face": 0.0})
		who.steps.append({"act": func(t: float, _delta: float) -> bool:
			who.beak = 0.6 + 0.4 * sin(t * 16.0)
			who.lean = Vector2(-0.12, 0.12 * sin(t * 6.0))
			who.wings = 0.3
			who.eyes = "happy"
			return t > 1.3})
		who.steps.append({"call": func() -> void:
			who.beak = 0.0
			who.wings = 0.0
			who.lean = Vector2.ZERO})
		who.steps.append({"trick": "hop"})
		let_go(who)


func visit() -> void:
	_sing(randi() % 3, 1.0, -20.0)
	cheer(1, ["wave", "admire"], 6.0)
