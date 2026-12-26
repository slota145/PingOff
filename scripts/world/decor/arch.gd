extends DecorPiece
## An ice gate: penguins run through it one after another and jump for joy.

var _next := 1.0
var _note := 0


func setup() -> void:
	wide = 1.05
	tall = 2.25
	feet = [Vector3(-0.86, 0, 0.22), Vector3(0.86, 0, 0.22)]


func live(delta: float) -> void:
	_next -= delta
	if _next <= 0.0:
		_next = randf_range(1.0, 2.2)
		var a := randf_range(0.2, PI - 0.2)
		twinkle(Vector3(cos(a) * 0.85, 1.17 + sin(a) * 0.85, 0.24) if randf() < 0.6 else Vector3([-0.86, 0.86].pick_random(), randf_range(0.3, 1.1), 0.24), 0.17)


func play() -> void:
	Sounds.play(self, "crystal", -8.0, 1.0)
	for i in 6:
		twinkle(Vector3(cos(i * PI / 5.0) * 0.85, 1.17 + sin(i * PI / 5.0) * 0.85, 0.24), 0.26)
	_note = 0
	_run(4, true)


func visit() -> void:
	_run(1, false)


## Ends of the way through: in front (0) and behind (1).
func ends() -> Array[Vector3]:
	var way := Vector3(sin(spot.z), 0, cos(spot.z))
	return [enclosure.map.free_near(home + way * 1.35), enclosure.map.free_near(home - way * 1.35)]


func _run(count: int, hurry: bool) -> void:
	var gates := ends()
	var guests := decor.friends(home, count, 9.0, land())
	for i in guests.size():
		var who := guests[i]
		take(who)
		# from the side where it is
		var from := gates[0] if who.position.distance_to(gates[0]) < who.position.distance_to(gates[1]) else gates[1]
		var to := gates[1] if from == gates[0] else gates[0]
		who.steps.append({"wait": i * 0.75, "eyes": "happy"})
		bring(who, from, hurry)
		var past := home + (to - home).normalized() * 0.55
		past.y = enclosure.map.height_at(past)
		who.steps.append({"way": PackedVector3Array([Vector3(home.x, home.y, home.z)]), "speed": 3.0, "eyes": "happy"})
		who.steps.append({"call": _through})
		who.steps.append({"way": PackedVector3Array([past]), "speed": 3.0, "eyes": "happy"})
		who.steps.append({"jump": to, "high": 0.9, "time": 0.55})
		let_go(who)
		who.steps.append({"trick": ["flap", "hop", "spin"].pick_random()})


func _through() -> void:
	_note += 1
	Sounds.play(self, "crystal", -11.0, 1.0 + 0.14 * _note)
	Puff.burst(decor, home + Vector3(0, 1.7, 0), 18, 80.0, 1.8, Color("#c9f1ff"), 0.045, 1.0, Vector3.DOWN, -2.0)
	for i in 3:
		twinkle(Vector3(randf_range(-0.7, 0.7), randf_range(1.5, 2.1), 0.26), 0.24)
