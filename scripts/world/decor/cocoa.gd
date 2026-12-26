extends DecorPiece
## The cocoa stall: one penguin serves, mugs with steam fly to the guests.

var _cups: Array[Node3D] = []
var _mug: Node3D
var _steam: Array[CPUParticles3D] = []
var _waiter: Resident
var _hot := 0.0


func setup() -> void:
	wide = 0.95
	tall = 2.0
	feet = [Vector3(-0.2, 0, 0.6), Vector3(0.2, 0, 0.6)]
	_cups = [node("Cup0"), node("Cup1")]
	_mug = node("Mug")
	_steam.append(steam(_mug.position + Vector3(0, 0.45, 0), 0.10, model))
	for cup in _cups:
		_steam.append(steam(cup.position + Vector3(0, 0.22, 0), 0.05, model))
	for one in _steam:
		one.emitting = true


func live(delta: float) -> void:
	_hot = maxf(0.0, _hot - delta)
	_mug.rotation.y = sin(time * 0.7) * 0.25 + smoothstep(0.0, 0.4, _hot) * sin(time * 6.0) * 0.4
	_mug.scale = Vector3.ONE * (1.0 + smoothstep(0.0, 0.4, _hot) * 0.08 * sin(time * 12.0))


func play() -> void:
	_hot = 2.0
	Sounds.play(self, "bell", -10.0, 1.3)
	_serve(3, true)


func visit() -> void:
	_serve(1, false)


func _serve(count: int, hurry: bool) -> void:
	var guests := decor.friends(home, count + 1, 9.0, land())
	if guests.is_empty():
		return
	if guests.size() > 1 and not (is_instance_valid(_waiter) and has(_waiter)):  # beside the counter, that everybody sees it
		guests.sort_custom(func(a: Resident, b: Resident) -> bool: return a.position.distance_squared_to(beside(Vector3(1.2, 0, 0.2))) < b.position.distance_squared_to(beside(Vector3(1.2, 0, 0.2))))
		_waiter = guests.pop_front()
		take(_waiter)
		come(_waiter, Vector3(1.25, 0, 0.25), hurry)
		_waiter.steps.append({"face": spot.z - 0.6})
		for i in guests.size() + 1:
			_waiter.steps.append({"trick": "wave" if i == 0 else "flap"})
		leave(_waiter)
	for i in mini(guests.size(), count):
		var who := guests[i]
		take(who)
		come(who, [Vector3(-0.55, 0, 1.35), Vector3(0.65, 0, 1.55), Vector3(-1.4, 0, 0.6)][i], hurry)
		who.steps.append({"call": func() -> void: who.steps.insert(1, {"face": toward(who.position)})})
		who.steps.append({"wait": 0.5 + i * 0.6, "eyes": "happy"})
		who.steps.append({"call": _send.bind(who)})
		who.steps.append({"wait": 0.75, "eyes": "happy"})
		who.steps.append({"face": 0.35 if who.position.x < home.x else -0.35})
		who.steps.append({"call": _hand_over.bind(who)})
		_drink(who)
		leave(who)
		who.steps.append({"trick": ["hop", "dance"].pick_random()})


func _send(who: Resident) -> void:
	Sounds.play(self, "whistle", -18.0, 1.6)
	fling(load_model("mug"), beside(Vector3(0, 0.75, 0.45)), who.position + Vector3(0, who.tall() * 0.42, 0), 0.7, 0.7, 0.0, func() -> void: pass)


func _hand_over(who: Resident) -> void:
	if is_instance_valid(who.carried):
		who.carried.queue_free()
	var mug := load_model("mug")
	who.carried = mug
	mug.scale = Vector3.ONE * 1.35
	mug.position = Vector3(0, who.tall() * 0.40, 0.55)
	who.add_child(mug)
	steam(Vector3(0, 0.22, 0), 0.05, mug).emitting = true


func _drink(who: Resident) -> void:
	who.steps.append({"act": func(t: float, _delta: float) -> bool:
		var sip := smoothstep(0.25, 0.75, 0.5 - 0.5 * cos(t * 2.1))
		if is_instance_valid(who.carried):
			who.carried.position = Vector3(0, who.tall() * (0.40 + 0.16 * sip), 0.55)
			who.carried.rotation.x = -0.5 * sip
		who.wings = 0.35
		who.lean.x = -0.10 * sip
		who.beak = 0.35 * sip
		who.eyes = "happy" if sip > 0.3 or fmod(t, 3.0) > 1.5 else "open"
		return t > 5.6})
	who.steps.append({"call": func() -> void:
		if is_instance_valid(who.carried):
			who.carried.queue_free()
		who.carried = null
		who.wings = 0.0
		who.beak = 0.0
		who.lean = Vector2.ZERO
		who.eyes = "open"
		MenuBay.hearts(enclosure, who, 2)})
