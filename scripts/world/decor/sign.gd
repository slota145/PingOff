extends DecorPiece
## The way to the fish: the board wobbles, and a real fish jumps out of the water.

const JUMP: Array[Vector2] = [Vector2(3.3, 2.0), Vector2(5.0, 2.75)]

var _board: Node3D
var _wobble := 0.0
var _fish: Node3D
var _leap: Tween


func setup() -> void:
	wide = 0.62
	tall = 1.4
	feet = [Vector3(0, 0, 0.22)]
	_board = node("Board")
	_fish = load_model("fish")
	_fish.hide()
	_fish.top_level = true
	add_child(_fish)


func live(delta: float) -> void:
	_wobble = maxf(0.0, _wobble - delta * 0.6)
	_board.rotation.z = sin(time * 1.1) * 0.012 + sin(time * 15.0) * 0.30 * _wobble * _wobble


func play() -> void:
	_wobble = 1.0
	Sounds.play(self, "creak", -10.0, 1.4)
	Puff.burst(decor, home + Vector3(0, 1.2, 0.1), 14, 70.0, 1.6, Color.WHITE, 0.05)
	jump()
	cheer(3, ["hop", "flap"], 8.0)


func visit() -> void:
	jump()


func jump() -> void:
	if _leap and _leap.is_running():
		return
	var from := Vector3(JUMP[0].x, enclosure.map.water, JUMP[0].y)
	var to := Vector3(JUMP[1].x, enclosure.map.water, JUMP[1].y)
	var flat := atan2(-(to.x - from.x), -(to.z - from.z)) + PI
	_fish.scale = Vector3.ONE * 1.5
	_fish.position = from
	_fish.show()
	enclosure.splash(from)
	_leap = _fish.create_tween()
	_leap.tween_method(func(t: float) -> void:
		_fish.position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * 2.0
		_fish.rotation = Vector3(-cos(t * PI) * 1.15, flat, sin(t * 26.0) * 0.18), 0.0, 1.0, 1.15)
	_leap.tween_callback(func() -> void:
		enclosure.splash(to)
		_fish.hide())
