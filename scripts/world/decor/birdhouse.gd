extends DecorPiece
## A little bird lives here: it flies a round, sits down on a penguin's head and sings.

const DOOR := Vector3(0, 1.20, 0.24)
const PERCH := Vector3(0, 1.10, 0.36)

var _bird: Node3D
var _wings: Array[Node3D] = []
## Seconds of the trip, or -1 at home.
var _trip := -1.0
var _from := Vector3.ZERO
var _friend: Resident
var _peek := 2.0
var _sung := 0
var _was := Vector3.ZERO


func setup() -> void:
	wide = 0.5
	tall = 1.75
	feet = [Vector3(0, 0, 0.2)]
	_bird = load_model("bird")
	_bird.top_level = true
	_bird.hide()
	add_child(_bird)
	_wings = [_bird.find_child("WingL", true, false) as Node3D, _bird.find_child("WingR", true, false) as Node3D]


func live(delta: float) -> void:
	if _trip >= 0.0:
		_fly(delta)
		return
	# at home it looks out now and then
	_peek -= delta
	if _peek < -2.4:
		_peek = randf_range(3.0, 7.0)
	_bird.visible = _peek < 0.0
	if _bird.visible:
		var out := sin(clampf(-_peek / 2.4, 0.0, 1.0) * PI)
		_bird.position = beside(DOOR + Vector3(0, -0.02, -0.18 + 0.20 * minf(out * 2.0, 1.0)))
		_bird.rotation = Vector3(0, spot.z + sin(time * 4.0) * 0.4 * out, 0)
		_flap(0.1)


func rest() -> void:
	_trip = -1.0
	_peek = 3.0
	_bird.hide()


func _flap(much: float) -> void:
	for i in 2:
		_wings[i].rotation.z = (1.0 if i == 0 else -1.0) * sin(time * 38.0) * much


func play() -> void:
	Sounds.play(self, "coo", -7.0, 1.9)
	if _trip >= 0.0:
		for i in 2:
			note(_bird.position)
		return
	_trip = 0.0
	_sung = 0
	_was = beside(PERCH)
	_bird.show()
	_friend = null
	var guests := decor.friends(home, 1, 8.0)
	if guests.is_empty():
		return
	_friend = guests[0]
	var who := _friend
	take(who)
	who.steps.append({"face": toward(who.position)})
	who.steps.append({"wait": 0.8, "eyes": "happy"})
	who.steps.append({"face": 0.0})
	who.steps.append({"act": func(t: float, _delta: float) -> bool:  # very still, only the eyes go up
		who.lean = Vector2(0, 0.05 * sin(t * 5.0) * float(t > 1.6))
		who.eyes = "happy" if t > 1.8 else "open"
		return t > 5.6})
	who.steps.append({"trick": "hop"})
	let_go(who)


func visit() -> void:
	if _trip < 0.0:
		play()


## Out of the door, a round over the bay, a rest on the head (or on the roof), and home.
func _fly(delta: float) -> void:
	_trip += delta
	var top := beside(Vector3(0, 1.85, 0))
	if is_instance_valid(_friend) and has(_friend) and _friend.visible:
		top = _friend.position + Vector3(0, _friend.tall() - 0.03, 0)
	var at: Vector3
	var sits := false
	if _trip < 2.6:
		var t := _trip / 2.6
		var round_ := home + Vector3(sin(t * TAU) * 1.7, 2.1 + 0.35 * sin(t * 9.0), 0.4 - cos(t * TAU) * 0.8)
		at = beside(PERCH).lerp(round_, smoothstep(0.0, 0.25, t)).lerp(top, smoothstep(0.72, 1.0, t))
	elif _trip < 5.4:
		at = top + Vector3(0, absf(sin(_trip * 5.0)) * 0.05, 0)
		sits = true
		if _trip > 2.9 + _sung * 0.55 and _sung < 4:
			_sung += 1
			note(at + Vector3(0, 0.3, 0))
			if _sung % 2 == 1:
				Sounds.play(self, "coo", -12.0, [1.8, 2.1, 1.95, 2.3][_sung - 1])
	else:
		var t := minf((_trip - 5.4) / 1.3, 1.0)
		at = top.lerp(beside(DOOR), smoothstep(0.0, 1.0, t)) + Vector3.UP * sin(t * PI) * 0.7
		if t >= 1.0:
			_trip = -1.0
			_peek = randf_range(2.0, 5.0)
			_bird.hide()
	var way := at - _was
	_was = at
	_bird.position = at
	if sits:
		_bird.rotation = Vector3(0, sin(_trip * 2.2) * 0.8, 0)
	elif Vector2(way.x, way.z).length() > 0.002:
		_bird.rotation.y = lerp_angle(_bird.rotation.y, atan2(way.x, way.z), 1.0 - exp(-10.0 * delta))
	_flap(0.12 if sits else 0.9)
