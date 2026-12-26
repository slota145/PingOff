extends Furniture
## The grandfather clock shows the real time. A tap: the hands whirl, it strikes, and the wooden penguin comes out. Whoever looks at the pendulum too long falls asleep.

var _pendulum: Node3D
var _hour: Node3D
var _minute: Node3D
var _bird: Node3D
var _bird_at: Vector3
var _now := 10.15
var _check := 0.0
var _last := -1
var _whirl := 0.0
var _busy := 0.0


func setup() -> void:
	stay = Vector2(8.0, 11.0)
	_pendulum = node("Pendulum")
	_hour = node("Hour")
	_minute = node("Minute")
	_bird = node("Penguin")
	_bird_at = _bird.position


func live(delta: float) -> void:
	_pendulum.rotation.z = 0.15 * sin(time * PI)
	_check -= delta
	if _check <= 0.0:
		_check = 4.0
		var now := Time.get_time_dict_from_system()
		_now = float(now.hour % 12) + float(now.minute) / 60.0
		if _last >= 0 and _last != int(now.hour):  # a whole hour
			strike()
		_last = now.hour
	_whirl = move_toward(_whirl, 0.0, delta / 1.8)
	_busy = maxf(0.0, _busy - delta)
	var shown := _now + 12.0 * smoothstep(0.0, 1.0, _whirl)
	_hour.rotation.z = -TAU * shown / 12.0
	_minute.rotation.z = -TAU * fposmod(shown, 1.0)


## Ding dong: the wooden penguin leans out three times.
func strike() -> void:
	if _busy > 0.0:
		return
	_busy = 3.6
	_whirl = 1.0
	var show_ := _bird.create_tween()
	show_.tween_interval(0.9)
	for i in 3:
		show_.tween_callback(func() -> void:
			Sounds.play(self, "bell", -9.0, 0.62 if i % 2 == 0 else 0.52)
			Sounds.play(self, "quack_%d" % (1 + i % 2), -13.0, 1.7)
			twinkle(Vector3(randf_range(-0.3, 0.3), 2.3, 0.45), 0.2))
		show_.tween_property(_bird, "position", _bird_at + Vector3(0, 0.02, 0.34), 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		show_.parallel().tween_property(_bird, "scale", Vector3.ONE * 1.55, 0.16)
		show_.tween_property(_bird, "rotation:x", 0.45, 0.10)
		show_.tween_property(_bird, "rotation:x", 0.0, 0.12)
		show_.tween_property(_bird, "position", _bird_at, 0.24)
		show_.parallel().tween_property(_bird, "scale", Vector3.ONE, 0.24)


func arrive(who: Resident, _slot: Node3D) -> void:
	who.eyes = "open"


## Left, right, left, right... good night.
func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	who.rotate_object_local(Vector3.UP, -1.0)  # so that we see its face
	if _busy > 0.0:
		if who.stance == "nap":
			who.stance = "stand"
			who.trick("hop")
		who.eyes = "open"
		who.watch = Vector2(0.4, 0.45)
		return
	var swing := sin(time * PI)
	who.watch = Vector2(0.35 + 0.30 * swing, -0.10)
	who.lean = Vector2(0, 0.09 * swing * smoothstep(0.5, 3.0, t))
	if t > 4.5:
		who.stance = "nap"
		who.eyes = "sleep"
		who.lean = Vector2.ZERO
		if fmod(t, 2.0) < delta:
			puff(to_local(who.global_position) + Vector3(0.1, who.tall() + 0.1, 0), 2, Color("#dff1ff"), 0.06, 0.8, 0.8)


func leave(who: Resident, _slot: Node3D) -> void:
	who.watch = Vector2.INF
	who.lean = Vector2.ZERO


func play() -> void:
	strike()
	super()
