extends DecorPiece
## The mirror ball: coloured spots run over the snow, and penguins dance.

const LONG := 8.0
const COLOURS: Array[Color] = [Color("#ff5fa2"), Color("#ffd23c"), Color("#4fd8ff"), Color("#7be05a"), Color("#b277ff"), Color("#ff8a3c")]

var _ball: Node3D
var _spots: Array[MeshInstance3D] = []
var _music: AudioStreamPlayer
var _left := 0.0
var _much := 0.0
var _next_star := 0.0


func setup() -> void:
	wide = 0.7
	tall = 1.75
	feet = [Vector3(-0.3, 0, 0.28), Vector3(0.1, 0, 0.25)]
	_ball = node("Ball")
	for i in 9:
		_spots.append(light_on_snow(1.3 if i % 3 else 1.7, COLOURS[i % COLOURS.size()]))
	_music = Sounds.loop(self, "band", -10.0)


func live(delta: float) -> void:
	_left = maxf(0.0, _left - delta)
	if hush():
		_left = 0.0
	var on := _left > 0.0
	if on != _music.playing:
		_music.playing = on
	_much = move_toward(_much, 1.0 if on else 0.0, delta * 2.0)
	_ball.rotate_y((0.6 + 2.6 * _much) * delta)
	for i in _spots.size():
		var a := time * (0.35 + 0.65 * _much) + i * TAU / _spots.size()
		var far := 1.25 + 0.95 * float(i % 3) + 0.25 * sin(time * 1.7 + i)
		var at := home + Vector3(cos(a) * far, 0, sin(a) * far * 0.8)
		at.y = maxf(enclosure.map.height_at(at), enclosure.map.water) + 0.05
		_spots[i].position = at
		var color := COLOURS[(i + int(time * 2.0) * int(_much > 0.5)) % COLOURS.size()]
		color.a = 0.26 + 0.60 * _much * (0.75 + 0.25 * sin(time * 9.0 + i))
		tint(_spots[i], color)
	_next_star -= delta * (1.0 + 5.0 * _much)
	if _next_star <= 0.0:
		_next_star = 1.3
		twinkle(_ball.position + Vector3(randf_range(-0.25, 0.25), randf_range(-0.2, 0.3), 0.36), 0.18)


func rest() -> void:
	_left = 0.0
	_music.stop()


func play() -> void:
	_left = LONG
	Sounds.play(self, "crystal", -10.0, 1.3)
	dance(6, 4)


func visit() -> void:
	dance(1, 1, 5.0)
