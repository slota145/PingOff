extends SeaBig
## The dolphin: always in a good mood, leaps in arcs as it swims, chatters. Tapped: a double somersault under a ball,
## which it catches with its nose.

const BALANCE := 3.6

## Somersaults of the present jump.
var _flips := 0
var _ball := 0.0
var _ball_from := Vector3.ZERO
var _chat := 0.0
var _stand := 0.0
var _next_leap := 3.0


func setup() -> void:
	need = 0.68
	nose = 0.62
	tail = 0.78
	super()
	radius = 0.55
	tall = 0.7
	hub = Vector3(0, 0.32, 0.0)
	pose(0.0)


func cruise() -> float:
	return 0.95


func _swim_about(delta: float) -> void:
	super(delta)
	_next_leap -= delta
	if _doing == Doing.SWIM and _next_leap < 0.0 and _pace > 0.7 and under < 0.1:  # on its way, straight on
		_next_leap = randf_range(3.0, 6.5)
		if not quiet() and not unseen and sea.room(position + global_basis.z * 1.3) > need \
				and _nobody(position + global_basis.z * 0.8) and _nobody(position + global_basis.z * 1.5):
			_flips = 0
			jump(0.75, 1.3, 0.8, 0.0)


func idle_show() -> void:
	if randf() < 0.45:
		_chat = 1.8
	elif randf() < 0.5:
		_flips = 0
		jump(1.0, 1.4, 0.95)


func landed() -> void:
	if _flips == 0:
		if randf() < 0.45 and not quiet():  # and once more
			_next_leap = 0.6
		if randf() < 0.6:
			_doing = Doing.SWIM
			_left = 10.0
			swim_to(_some_water(), need)
		return
	_doing = Doing.SHOW
	_left = BALANCE
	_face = 0.0


func play() -> void:
	joy = 5.0
	if _doing == Doing.JUMP or leaping() or (_doing == Doing.DIVE and under > 0.4):
		_chat = 1.5
		return
	_flips = 2
	_ball = 0.001
	_stand = 0.0
	jump(2.1, 1.5, 1.45)
	_ball_from = position + Vector3(0, 0.75, 0) + global_basis.z * 0.35


func took_off() -> void:
	if _flips > 0:
		sound("jump", -10.0, 1.15)
		admire()


func show_(delta: float) -> void:
	turn_to(to_player() + sin(time * 1.1) * 0.35, delta, 1.6)
	if _left < 0.0:
		_rest(randf_range(3.0, 5.0))
		_chat = 1.6


func pose(delta: float) -> void:
	blink(delta)
	var soft := 1.0 - exp(-6.0 * delta) if delta > 0.0 else 1.0
	var beat := time * lerpf(2.2, 6.5, _pace)
	var amount := lerpf(0.07, 0.19, _pace)
	_stand = lerpf(_stand, 1.0 if _doing == Doing.SHOW else 0.0, soft * 0.8)
	var pitch := sin(beat + 0.6) * 0.05 * _pace - 0.22 * (1.0 - _pace)
	var lift := 0.17 + sin(time * 1.5) * 0.03 - 0.05 * _pace
	var squash := 1.0
	var arch := 0.0
	var flap := sin(time * 1.7) * 0.10
	if _doing == Doing.JUMP:
		var now := jump_pose()
		var t := flown()
		pitch = now.x + (TAU * _flips * smoothstep(0.02, 0.98, t))
		lift = 0.17 + now.y
		squash = now.z
		amount = 0.06
		beat = time * 12.0
		arch = -0.24 * sin(t * PI) - (0.10 * sin(t * PI) if _flips > 0 else 0.0)  # like in the picture
		flap = 0.35 * sin(t * PI)
	elif _doing == Doing.DIVE and not _moved_over:
		pitch += 0.9 * sin(under * PI * 0.8)
		arch = -0.12 * sin(under * PI)
	elif leaping():
		pitch = 0.2
		amount = 0.25
		beat = time * 14.0
	# upright in the water, the nose up under the ball
	pitch = lerpf(pitch, -0.78 + sin(time * 3.4) * 0.05, _stand)
	lift = lerpf(lift, 0.42 + sin(time * 3.4) * 0.035, _stand)
	flap += _stand * (0.35 + sin(time * 6.8) * 0.25)
	hold((Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, sin(time * 1.1) * 0.05 * (1.0 - _stand) + sin(time * 3.4) * 0.05 * _stand)).scaled_local(Vector3(1.0 / sqrt(squash), 1.0 / sqrt(squash), squash)),
		Vector3(0, lift - under * 1.15, 0))
	for i in 4:
		flex("B%d" % (i + 1), sin(beat - i * 0.7) * amount * (0.45 + 0.35 * i) + arch + _stand * 0.16)
	bend("FlipperL", Vector3(sin(time * 1.3) * 0.10, 0, flap))
	bend("FlipperR", Vector3(sin(time * 1.3) * 0.10, 0, -flap))
	_chat = maxf(0.0, _chat - delta)
	var open := maxf(0.0, sin(time * 21.0)) * 0.22 * smoothstep(0.0, 0.2, _chat) + (0.14 if _doing == Doing.JUMP or leaping() else 0.0) + sin(time * 1.2) * 0.03
	bend("Jaw", Vector3(maxf(-0.05, open) * (1.0 - _stand), 0, 0))
	_play_ball(delta)


## The ball flies high over the somersaults and lands on the nose.
func _play_ball(delta: float) -> void:
	var ball := _parts["Ball"]
	if _ball <= 0.0:
		return
	_ball += delta
	var nose_now := model.global_transform * Vector3(0, 0.33, 0.66) + Vector3(sin(time * 3.4) * 0.02, 0.135, 0.0)
	if _doing == Doing.JUMP and _flips > 0:
		var t := clampf((_jump - _crouch * 0.5) / (_crouch * 0.5 + _air + _after), 0.0, 1.0)
		var goal := _to + Vector3(0, 1.32, 0) + global_basis.z * 0.42
		ball.global_transform = Transform3D(Basis.from_euler(Vector3(time * 5.0, 0, time * 3.0)), _ball_from.lerp(goal, t) + Vector3(0, 4.0 * t * (1.0 - t) * 3.0, 0))
		ball.scale = Vector3.ONE * maxf(0.001, smoothstep(0.0, 0.25, _ball))
	elif _doing == Doing.SHOW and _left > 0.35:
		var to := ball.global_position.lerp(nose_now, 1.0 - exp(-16.0 * delta))
		ball.global_transform = Transform3D(Basis.from_euler(Vector3(0.3, time * 5.0, 0)), to)
	else:  # thrown away with a last nod
		_ball = 0.0
		ball.scale = Vector3.ONE * 0.001
		if not unseen:
			Puff.burst(enclosure, ball.global_position, 16, 90.0, 2.4, Color("#ffd23c"), 0.045, 0.7)
