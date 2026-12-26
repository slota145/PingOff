extends Furniture
## The rocking chair: to and fro. Tapped while it goes high, it spins like a merry-go-round.

var _rock: Node3D
var _wide := 0.03
var _phase := 0.0
var _spin := 0.0
var _creak := 0.0


func setup() -> void:
	stay = Vector2(8.0, 13.0)
	_rock = node("Rock")  # its pivot is the middle of the circle of the runners: they stay on the floor


func live(delta: float) -> void:
	var who := HouseBits.here(self, sits[0])
	_wide = lerpf(_wide, 0.15 if who else 0.015, 1.0 - exp(-0.55 * delta))
	var before := sin(_phase)
	_phase += delta * 2.7
	_spin = move_toward(_spin, 0.0, delta / 1.5)
	_rock.rotation = Vector3(_wide * sin(_phase), 2.0 * TAU * smoothstep(0.0, 1.0, 1.0 - _spin) if _spin > 0.0 else 0.0, 0)
	_creak -= delta
	if who and _creak <= 0.0 and before < 0.0 and sin(_phase) >= 0.0:
		_creak = 4.5
		Sounds.play(self, "creak", -22.0, 1.6)


func arrive(_who: Resident, _slot: Node3D) -> void:
	_wide = maxf(_wide, 0.28)


func at_work(who: Resident, _slot: Node3D, t: float, _delta: float) -> void:
	who.wings = clampf((_wide - 0.2) * 3.0, 0.0, 0.8) * (0.5 + 0.5 * sin(_phase + 0.6))
	who.eyes = "happy" if _wide > 0.2 or t < 5.0 else "sleep"


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0


func play() -> void:
	if _wide > 0.26 and _spin <= 0.0 and HouseBits.here(self, sits[0]):
		_spin = 1.0
		Sounds.play(self, "carousel", -13.0, 1.6)
		var stars := create_tween()
		for i in 7:
			stars.tween_interval(0.2)
			stars.tween_callback(func() -> void: twinkle(Vector3(1.0 * cos(i * 2.2), 1.7 + 0.2 * sin(i * 1.7), 0.8 * sin(i * 2.2)), 0.2))
	else:
		_wide = minf(_wide + 0.20, 0.40)
		Sounds.play(self, "creak", -12.0, 1.3)
	super()
