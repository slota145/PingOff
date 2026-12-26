extends DecorPiece
## Plays a tune: notes fly out of the horn, and everybody dances.

const LONG := 8.0

var _record: Node3D
var _horn: Node3D
var _crank: Node3D
var _music: AudioStreamPlayer
var _left := 0.0
var _speed := 0.0
var _next_note := 0.0


func setup() -> void:
	wide = 0.7
	tall = 1.45
	feet = [Vector3(0, 0, 0.45)]
	_record = node("Record")
	_horn = node("Horn")
	_crank = node("Crank")
	_music = Sounds.loop(self, "ukulele", -9.0)


func live(delta: float) -> void:
	_left = maxf(0.0, _left - delta)
	if hush():
		_left = 0.0
	var on := _left > 0.0
	if on != _music.playing:
		_music.playing = on
	_speed = move_toward(_speed, 5.5 if on else 0.5, delta * 5.0)
	_record.rotate_y(-_speed * delta)
	_crank.rotate_x(maxf(0.0, _speed - 0.5) * delta)
	var beat := absf(sin(time * 5.6)) * smoothstep(0.5, 3.0, _speed)
	_horn.scale = Vector3.ONE * (1.0 + 0.09 * beat)
	_horn.rotation.z = sin(time * 2.8) * 0.06 * smoothstep(0.5, 3.0, _speed) + 0.01 * sin(time)
	if on:
		_next_note -= delta
		if _next_note <= 0.0:
			_next_note = 0.42
			note(beside(Vector3(-0.1, 1.15, 0.35)))


func rest() -> void:
	_left = 0.0
	_music.stop()


func play() -> void:
	_left = LONG
	_next_note = 0.0
	dance(5, 4)


## By itself only quietly: one of them winds it up and hums.
func visit() -> void:
	for who in decor.friends(home, 1, 6.0, land()):
		take(who)
		bring(who, enclosure.map.free_near(beside(Vector3(0.95, 0, 0.5))), false)
		who.steps.append({"call": func() -> void:
			_speed = 5.0
			note(beside(Vector3(-0.1, 1.15, 0.35)))})
		who.steps.append({"trick": "dance"})
		let_go(who)
