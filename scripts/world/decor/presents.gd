extends DecorPiece
## Every tap opens another box, and something silly jumps out.

const FUN: Array[String] = ["jack", "herring", "papers", "snowball", "bird"]

var _boxes: Array[Node3D] = []
var _lids: Array[Node3D] = []
var _lid_rest: Array[Transform3D] = []
var _busy: Array[bool] = [false, false, false, false]
var _next := 0
var _fun := 0
var _shake := 0.0
var _wiggle := 2.0
var _who := 0


func setup() -> void:
	wide = 0.8
	tall = 1.0
	feet = [Vector3(0, 0, 0.6)]
	for i in 4:
		_boxes.append(node("Box%d" % i))
		_lids.append(node("Lid%d" % i))
		_lid_rest.append(_lids[i].transform)


## Now and then something stirs inside.
func live(delta: float) -> void:
	_wiggle -= delta
	if _wiggle <= 0.0:
		_wiggle = randf_range(2.5, 5.0)
		_who = randi() % 4
		_shake = 0.5
	_shake = maxf(0.0, _shake - delta)
	_boxes[_who].rotation.z = sin(time * 34.0) * 0.07 * minf(_shake * 4.0, 1.0)


func rest() -> void:
	for i in 4:
		_lids[i].transform = _lid_rest[i]
		_busy[i] = false


func play() -> void:
	var box := -1
	for i in 4:
		if not _busy[(_next + i) % 4]:
			box = (_next + i) % 4
			break
	if box < 0:
		return
	_next = box + 1
	_busy[box] = true
	var lid := _lids[box]
	var base := _lid_rest[box].origin
	Sounds.play(self, "shake", -10.0, 1.3)
	var open := lid.create_tween()
	open.tween_property(lid, "position", base + Vector3(0, 0.08, 0), 0.10)
	open.tween_property(lid, "position", base, 0.10)
	open.tween_callback(_surprise.bind(box))
	open.tween_property(lid, "position", base + Vector3(0.12, 0.75, -0.10), 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	open.parallel().tween_property(lid, "rotation", Vector3(-0.5, 0.4, -0.5), 0.28)
	open.tween_interval(1.5)
	open.tween_property(lid, "position", base, 0.35).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	open.parallel().tween_property(lid, "rotation", Vector3.ZERO, 0.2)
	open.tween_callback(func() -> void:
		lid.transform = _lid_rest[box]
		_busy[box] = false)


func _surprise(box: int) -> void:
	var from := _lids[box].global_position
	Sounds.play(self, "confetti", -10.0, 1.2)
	for color in Toys.NOTES:
		Puff.burst(decor, from, 8, 40.0, 4.2, color, 0.045, 1.1)
	var what := FUN[_fun % FUN.size()]
	_fun += 1
	match what:
		"jack":
			_jack(box)
		"herring":
			var fish := load_model("herring")
			var guests := decor.friends(home, 1, 9.0)
			var to := home + Vector3(1.6, 0, 1.0)
			if not guests.is_empty():
				to = guests[0].position + Vector3(0, guests[0].tall() * 0.8, 0)
				_catch(guests[0])
			fling(fish, from, to, 1.5, 0.95, 2.0, func() -> void:
				Sounds.play(decor, "munch", -8.0, 1.1)
				Puff.burst(decor, to, 10, 70.0, 1.6, Color("#dff8ff"), 0.04))
			return
		"papers":
			Sounds.play(self, "success", -10.0, 1.3)
			for color in Toys.NOTES:
				Puff.burst(decor, from, 22, 30.0, 6.5, color, 0.06, 1.7, Vector3.UP, -5.0)
		"snowball":
			for who in decor.friends(home, 1, 9.0):
				take(who)
				who.steps.append({"face": toward(who.position)})
				who.steps.append({"wait": 1.6, "eyes": "open"})
				who.steps.append({"trick": "sneeze"})
				let_go(who)
				snowball(from, who.position + Vector3(0, who.tall() * 0.85, 0.2), func() -> void: Sounds.play(decor, "boing", -14.0, 1.4))
				return
		"bird":
			var bird := load_model("bird")
			Sounds.play(self, "coo", -8.0, 1.8)
			fling(bird, from, home + Vector3(3.5, 6.0, -5.0), 0.8, 1.9, 0.0, func() -> void: pass)
	cheer(3, ["hop", "spin", "flap"], 8.0)


## The clown on a spring; those who stand near jump with fright and laugh.
func _jack(box: int) -> void:
	Sounds.play(self, "boing", -4.0, 1.1)
	var jack := load_model("jack")
	_boxes[box].add_child(jack)
	jack.position = _lid_rest[box].origin
	jack.scale = Vector3(1, 0.05, 1)
	var up := jack.create_tween()
	up.tween_property(jack, "scale", Vector3.ONE * 1.15, 0.9).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	up.parallel().tween_property(jack, "rotation:z", 0.25, 0.25)
	up.tween_property(jack, "rotation:z", -0.25, 0.25)
	up.tween_property(jack, "rotation:z", 0.0, 0.2)
	up.tween_property(jack, "scale", Vector3(1, 0.05, 1), 0.22)
	up.tween_callback(jack.queue_free)


func _catch(who: Resident) -> void:
	take(who)
	who.steps.append({"face": toward(who.position)})
	who.steps.append({"act": func(t: float, _delta: float) -> bool:
		who.beak = minf(t * 4.0, 1.0) if t < 0.85 else 0.5 + 0.5 * sin(t * 24.0)
		who.eyes = "happy"
		who.lean.x = -0.12
		return t > 1.6})
	who.steps.append({"call": func() -> void: who.beak = 0.0})
	who.steps.append({"trick": "hop"})
	let_go(who)


func visit() -> void:
	_shake = 1.0
	for who in decor.friends(home, 1, 7.0, land()):
		take(who)
		bring(who, enclosure.map.free_near(beside(Vector3(1.0, 0, 0.7))), false)
		who.steps.append({"call": func() -> void: who.steps.insert(1, {"face": toward(who.position)})})
		who.steps.append({"trick": "admire"})
		let_go(who)
