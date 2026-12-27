class_name FlockFinale
extends Node3D
## The end of the run. tower: the crowd climbs on itself, the more penguins the higher the step of the rainbow stairs the leader jumps on.
## walrus: they tickle a giant until his sleigh slides into the water. It always ends well.

signal shook(how: float)
signal finished

const KINDS: Array[String] = ["tower", "walrus"]
const STEP := 1.5
const ROWS: Array[int] = [2, 4, 6, 8, 10, 12]
const HIGH := 0.78
const BIG := 4.0

var kind := "tower"
var view: FlockView
var step := 1
## 0..1: how ticklish it already is.
var tickle := 0.0
var time := 0.0
var done := false
## Where the camera should be and what it looks at.
var eye := Vector3.ZERO
var look := Vector3.ZERO
var _z := 0.0
var _birds: Array[Dictionary] = []
var _model: Node3D
var _seals: Array[Node3D] = []
var _laugh := 0.0
var _slide := -1.0
var _landed := false
var _jumped := false
var _leader_from := Vector3.ZERO
var _splash := false
var _giggled := 0.0
var _rest: Dictionary[String, Vector3] = {}


func build(what: String, run_view: FlockView) -> void:
	kind = what
	view = run_view
	_z = -view.run.road.length
	var hill := FlockKit.model("stairs" if kind == "tower" else "walrus_hill")
	hill.position.z = _z - (6.0 if kind == "tower" else 8.0)
	add_child(hill)
	if kind == "tower":
		_model = FlockKit.model("trophy")
		_model.position = hill.position + Vector3(0, STEP * 6.0, -15.9)
		add_child(_model)
		for i in 4:
			var seal := FlockKit.model("seal")
			seal.position = hill.position + Vector3([-9.5, -12.0, 9.5, 12.0][i], 0, [-1.0, 1.4, -1.0, 1.4][i])
			seal.rotation.y = [0.6, 0.8, -0.6, -0.8][i]
			seal.scale = Vector3.ONE * 1.5
			add_child(seal)
			_seals.append(seal)
	else:
		_model = FlockKit.model("giant")
		_model.position = Vector3(0, 0, _z - 16.0)
		add_child(_model)
	for part: Node3D in _model.find_children("*", "Node3D", true, false):
		_rest[str(part.name)] = part.position
	visible = false


## The crowd has arrived.
func begin() -> void:
	view.hands_off = true
	step = FlockRun.prize_step(view.run.count())
	time = 0.0
	_leader_from = view.leader_at()
	var birds := view.run.birds
	var index := 1
	var places: Array[Vector3] = []
	if kind == "tower":
		var rows := mini(ROWS[step - 1], 13)
		while rows > 1 and rows * (rows + 1) / 2 > birds.size() - 1:
			rows -= 1
		if birds.size() < 2:
			rows = 0
		for row in rows:
			for k in rows - row:
				places.append(Vector3((k - (rows - row - 1) / 2.0) * 0.86, row * HIGH, _z - 12.6 + 0.05 * row))
	else:
		places = _tickle_places()
	var spare := 0
	while index < birds.size():
		var to: Vector3
		if index - 1 < places.size():
			to = places[index - 1]
		else:  # the others cheer at both sides
			var side := -1.0 if spare % 2 else 1.0
			var k := spare / 2
			to = Vector3(side * ((6.6 if kind == "tower" else 5.6) + 0.95 * (k % 5) + 0.4 * (k / 5 % 2)), 0, _z - 8.5 + 1.0 * (k / 5) - 0.25 * (k % 5))
			spare += 1
		var bird := birds[index]
		_birds.append({"who": bird.who, "from": Vector3(bird.at.x, 0, -bird.at.y), "to": to, "wait": 0.25 + (0.16 * to.y / HIGH + 0.02 * absf(to.x) if to.y > 0.1 else 0.0) if kind == "tower" else 0.01 * index,
			"step": bird.step, "up": index - 1 < places.size()})
		index += 1


func _tickle_places() -> Array[Vector3]:
	var out: Array[Vector3] = []
	var home := _model.position
	for k in 20:  # on the belly
		var a := -1.05 + 2.1 * float(k % 5) / 4.0 + (0.12 if (k / 5) % 2 else -0.05)
		var b := -0.45 + 0.38 * (k / 5)
		out.append(home + Vector3(3.9 * cos(b) * sin(a), 5.0 + 3.0 * sin(b), 0.35 + 3.6 * cos(b) * cos(a)))
	for k in 12:  # on the sleigh in front of him
		out.append(home + Vector3(-3.9 + 7.8 * (k % 6) / 5.0, 3.15, 5.2 + 1.1 * (k / 6)))
	for k in 3:  # on his head
		out.append(home + Vector3(-0.7 + 0.7 * k, 12.5 - 0.15 * absf(k - 1.0), 0.0))
	for k in 24:  # round the sleigh
		var side := -1.0 if k % 2 else 1.0
		out.append(home + Vector3(side * (5.5 + 0.8 * (k / 2 % 2)), 0, 6.0 - 1.1 * (k / 2)))
	return out


func tap() -> void:
	if kind == "walrus" and time > 1.0 and _slide < 0.0:
		tickle = minf(1.0, tickle + 0.045)
		_laugh = 1.0


func frame(delta: float) -> void:
	time += delta
	view.crowd.begin()
	if kind == "tower":
		_tower(delta)
	else:
		_walrus(delta)
	view.crowd.finish()


func _bird(one: Dictionary, delta: float, shift := Vector3.ZERO) -> void:
	var t := clampf((time - float(one.wait)) / 0.75, 0.0, 1.0)
	var to: Vector3 = one.to + (shift if one.up else Vector3.ZERO)
	var at := (one.from as Vector3).lerp(to, t)
	at.y += sin(t * PI) * (1.0 + 0.35 * maxf(0.0, to.y))
	one.step += delta * (13.0 if t < 1.0 else 8.0)
	var glad := 1.0 if t >= 1.0 else 0.3
	var turned := Basis(Vector3.UP, PI if t < 1.0 or (kind == "walrus" and _slide < 0.0 and one.up) else 0.25 * sin(float(one.step) * 0.3))
	if t >= 1.0 and not one.up:
		at.y += absf(sin(float(one.step) * 0.8)) * 0.35
	view.crowd.put(one.who, at, turned, one.step, 1.0 if t < 1.0 else 0.0, glad, 0.0, 1.0 if to.y < 0.2 else 0.0)


func _tower(delta: float) -> void:
	var shake := 0.05 * sin(time * 5.0) * (0.0 if _landed else 1.0)
	for one in _birds:
		_bird(one, delta, Vector3(shake * (one.to as Vector3).y * 0.35, 0, 0))
	for i in _seals.size():
		_clap(_seals[i], i)
	var rows := 0.0
	for one in _birds:
		if one.up:
			rows = maxf(rows, (one.to as Vector3).y / HIGH + 1.0)
	var up_at := 1.0 + 0.16 * rows
	var top := Vector3(0, rows * HIGH, _z - 12.6)
	var goal := Vector3(0, STEP * step, _z - 6.0 - 8.6 - 1.25 * (step - 1) - 0.65)
	var t := clampf((time - up_at) / 0.9, 0.0, 1.0)
	var at := _leader_from.lerp(top, t) + Vector3(0, sin(t * PI) * 1.4, 0)
	if time > up_at + 1.3:
		var q := clampf((time - up_at - 1.3) / 0.8, 0.0, 1.0)
		at = top.lerp(goal, q) + Vector3(0, sin(q * PI) * 2.2, 0)
		if not _jumped:
			_jumped = true
			Sounds.play(self, "jump", -8.0)
		if q >= 1.0 and not _landed:
			_landed = true
			_party(goal)
			Sounds.play(self, "fanfare", -7.0)
			Sounds.play(self, "crowd_yay", -9.0)
			shook.emit(0.5)
	_put_leader(at, _landed, delta)
	if _landed:
		view.leader.position.y += absf(sin(time * 7.0)) * 0.4
		_model.rotation.y += delta * (2.0 if step == 6 else 0.4)
		if fmod(time, 0.45) < delta:
			Puff.burst(self, goal + Vector3(randf_range(-6, 6), randf_range(3, 5), randf_range(-1, 3)), 20, 180.0, 5.0, Color.from_hsv(randf(), 0.6, 1.0), 0.13, 1.4, Vector3.UP, -4.0)
		if time > up_at + 4.6 and not done:
			done = true
			finished.emit()
	var high := clampf(at.y, 0.0, 9.5)
	eye = Vector3(0, 4.2 + high * 0.55, _z + 6.5 - high * 0.10)
	look = Vector3(0, 1.4 + high * 0.62, _z - 13.0)


func _walrus(delta: float) -> void:
	_laugh = maxf(0.0, _laugh - delta * 1.6)
	if _slide < 0.0 and time > 1.0:
		tickle = minf(1.0, tickle + delta * (0.11 + 0.0008 * _birds.size()))
		if time - _giggled > 2.4:
			_giggled = time
			_laugh = 1.0
			Sounds.play(self, "flock_laugh", -13.0 + 6.0 * tickle, 0.92 + 0.14 * tickle)
			shook.emit(0.15 + 0.2 * tickle)
		if tickle >= 1.0:
			_slide = 0.0
			Sounds.play(self, "whistle", -8.0, 0.7)
			shook.emit(0.4)
	var joy := 0.35 + 0.65 * maxf(_laugh, tickle)
	var shift := Vector3.ZERO
	if _slide >= 0.0:
		_slide += delta
		var t := clampf(_slide / 2.1, 0.0, 1.0)
		var far := t * t * 27.0
		shift = Vector3(0, -_drop(far) - (1.6 * smoothstep(0.88, 1.0, t)), -far)
		if t >= 1.0 and not _splash:
			_splash = true
			Sounds.play(self, "whale_splash", -5.0)
			Sounds.play(self, "crowd_yay", -8.0)
			shook.emit(0.9)
			for k in 7:
				Puff.burst(self, _model.position + Vector3(-7.0 + 2.3 * k, 0, 4), 26, 30.0, 15.0, Color("#bfeefb") if k % 2 else Color("#ffffff"), 0.32, 1.5)
			_party(Vector3(0, 7, _z - 20.0))
		if _splash:
			shift.y += 0.25 * sin(time * 2.2)
	var home := Vector3(0, 0, _z - 16.0)
	_model.position = home + shift
	_model.rotation.x = -0.05 * smoothstep(0.0, 0.5, _slide) if not _splash else 0.03 * sin(time * 1.8)
	var beat := sin(time * 17.0) * joy
	var head := _model.find_child("Laugh", true, false) as Node3D
	head.position = _rest["Laugh"] + Vector3(0, 0.16 * absf(beat), 0)
	head.rotation = Vector3(-0.22 * joy + 0.06 * beat, 0.10 * sin(time * 2.3), 0.10 * sin(time * 3.1) * joy)
	var belly := _model.find_child("Belly", true, false) as Node3D
	belly.scale = Vector3(1.0 + 0.025 * beat, 1.0 - 0.03 * beat, 1.0 + 0.025 * beat)
	(_model.find_child("ArmR", true, false) as Node3D).rotation = Vector3(-0.3, 0, 2.35 + 0.35 * sin(time * 7.0) * joy)
	(_model.find_child("ArmL", true, false) as Node3D).rotation = Vector3(-0.75 + 0.25 * sin(time * 9.0) * joy, 0, -0.55 if not _splash else -2.35 + 0.35 * sin(time * 6.0))
	(_model.find_child("FootL", true, false) as Node3D).rotation.x = -0.25 * absf(sin(time * 8.0)) * joy
	(_model.find_child("FootR", true, false) as Node3D).rotation.x = -0.25 * absf(sin(time * 8.0 + 1.2)) * joy
	for one in _birds:
		var place: Vector3 = one.to
		var riding: bool = one.up and (place.y > 0.5)
		_bird(one, delta, (shift if riding else Vector3.ZERO) + (Vector3(0, 0.10 * absf(sin(time * 12.0 + place.x)), 0) if riding and time > 1.0 else Vector3.ZERO))
	var t2 := clampf((time - 0.2) / 0.8, 0.0, 1.0)
	var lap := home + Vector3(0, 3.15, 4.7)
	_put_leader(_leader_from.lerp(lap, t2) + Vector3(0, sin(t2 * PI) * 2.4, 0) + shift, _splash, delta)
	if _splash and fmod(time, 0.5) < delta:
		Puff.burst(self, _model.position + Vector3(randf_range(-7, 7), randf_range(7, 11), 4), 20, 180.0, 5.0, Color.from_hsv(randf(), 0.6, 1.0), 0.15, 1.4, Vector3.UP, -4.0)
	if _slide > 4.6 and not done:
		done = true
		finished.emit()
	var away := clampf(-shift.z, 0.0, 27.0)
	eye = Vector3(0, 6.6 + away * 0.10, _z + 5.0 - away * 0.62)
	look = Vector3(0, 5.6 - away * 0.12, _z - 16.0 - away)


## How much lower the hill is so far down (tools/blender/flock_finale.py walrus_hill).
func _drop(far: float) -> float:
	var z := far + 8.0
	return pow(maxf(0.0, (z - 12.0) / 20.0), 1.3)


func _put_leader(at: Vector3, front: bool, delta: float) -> void:
	if not is_instance_valid(view.leader):
		return
	view.leader.position = at
	view.leader.walked += delta * 2.0
	view.leader.wings = 1.0
	view.leader.rotation.y = lerp_angle(view.leader.rotation.y, 0.0 if front else PI, 1.0 - exp(-8.0 * delta))


func _clap(seal: Node3D, i: int) -> void:
	var a := 0.5 + 0.5 * sin(time * (11.0 if _landed else 6.0) + i)
	for part: Array in [["ArmL", 1.0], ["ArmR", -1.0]]:
		var arm := seal.find_child(part[0], true, false) as Node3D
		if arm:
			arm.rotation = Vector3(-0.9, 0, float(part[1]) * (0.85 * a - 0.1))
	seal.position.y = absf(sin(time * 5.0 + i)) * (0.25 if _landed else 0.05)


func _party(at: Vector3) -> void:
	for color: String in ["#ff5d7a", "#ffd23c", "#5aa8ff", "#7ddc7a", "#a78bfa"]:
		Puff.burst(self, at + Vector3(randf_range(-2, 2), 1.5, 1.0), 24, 75.0, 10.0, Color(color), 0.14, 1.8, Vector3.UP, -7.0)
