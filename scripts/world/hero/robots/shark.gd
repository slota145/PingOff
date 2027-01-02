extends HeroRobot
## The robot shark that turns into a hovercraft. It swims through the air of the streets as if they were the sea, up walls and over roofs, and bites; the
## hovercraft races over land and water alike. Its turbines are the two great fans, and its fin stays on the back of both.

## How high the heart is over the ground, as a shark and as a hovercraft.
const HIGH := 1.95
const LOW := 1.08
const SMALL: Array[String] = ["MastL", "MastR", "SaddleL", "SaddleR", "Glass", "Jaw", "Stem"]

var _blades: Array[Node3D] = []
var _spin := 0.0
var _whirl := 0.0
## Where it is in the stroke of its tail, and how strong the strokes are.
var _stroke := 0.0
var _swing := 0.3
var _open := 0.0
var _snap := 0.0
var _rage := 0.0
var _sink := 0.0
var _puff := 0.0
var _roll_round := 0.0
var _was_fast := 0.0
var _bend_ := 0.0


func build() -> void:
	_take("bot_shark", {})
	for name: String in ["Skull", "Jaw", "Body", "Rear", "Stem", "Tail"]:
		_parts[name] = _piece("bot_fin", name)
	for n in 2:
		_blades.append(_piece("bot_fin", "Blades", false))
	for part: String in SMALL:
		(_parts[part] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func passenger() -> Vector3:
	return Vector3(0, lerpf(1.1, 1.15, shape), lerpf(0.75, -0.2, shape))


func leaves_as() -> float:
	return 1.0


## It sends out a wave: the nose goes up and down.
func fire() -> void:
	_puff = 1.0


func land(hard: float) -> void:
	_sink = clampf(hard / 40.0, 0.12, 0.6)


func bite() -> void:
	_snap = 1.0
	_open = 0.0


func roar() -> void:
	_open = 1.0
	_rage = 1.0


## Once round its own axis.
func twirl() -> void:
	_roll_round = 1.0
	_open = 0.6


func fresh() -> void:
	_fresh = true
	_sink = 0.6
	_open = 1.0
	_rage = 1.0


# --- the parts ---

func fold() -> void:
	var s1 := sin(_stroke) * _swing
	var s2 := sin(_stroke - 0.9) * _swing
	var s3 := sin(_stroke - 1.8) * _swing
	# the shark itself: one piece behind the other, and in the hovercraft all of it is rolled up under the cabin
	var inner := _k(0.05, 0.6)
	var body := _at(0, 0, 0, 0, -0.10 * s1)
	_blend("Body", inner, body, 1.0, Vector3.ZERO, Vector3(0, -0.12, -0.75), 0.60)
	var head := body * _at(0, 0.02, 0.98, -0.18 * _open + 0.10 * _snap, -0.16 * s1 - 0.25 * _bend_)
	_blend("Skull", _k(0.05, 0.55), head, 1.0, Vector3.ZERO, Vector3(0, -0.16, -0.15), 0.58)
	var jaw := _parts["Skull"].transform * _at(0, -0.30, 0.62, 0.50 * _open * (1.0 - inner)) * Transform3D(Basis.from_scale(Vector3(0.97, 1.0, 0.90)), Vector3.ZERO)
	_parts["Jaw"].transform = jaw
	var rear := body * _at(0, 0, -0.90, 0, 0.30 * s1 + 0.30 * _bend_)
	_blend("Rear", _k(0.0, 0.5), rear, 1.0, Vector3.ZERO, Vector3(0, -0.20, -1.0), 0.45)
	var stem := rear * _at(0, 0.02, -1.48, 0, 0.45 * s2 + 0.30 * _bend_)
	_blend("Stem", _k(0.0, 0.45), stem, 1.0, Vector3.ZERO, Vector3(0, -0.25, -1.4), 0.45)
	var tail := stem * _at(0, 0.03, -1.05, 0, 0.65 * s3 + 0.25 * _bend_)
	_blend("Tail", _k(0.0, 0.42), tail, 1.0, Vector3.ZERO, Vector3(0, -0.38, -1.6), 0.12)
	# the fin slides from the back to behind the cabin
	_blend("Dorsal", _k(0.3, 0.85), body * _at(0, 0.80, -0.05), 1.0, Vector3(0, 0.35, 0), Vector3(0, 0.52, -0.95), 0.72)
	# the turbines swing up and grow into the fans
	for n in 2:
		var s := -1.0 if n == 0 else 1.0
		var side := "L" if n == 0 else "R"
		_blend("Fan" + side, _k(0.25, 0.9), body * _at(s * 1.18, 0.20, -0.15, 0.08, 0, s * -0.10), 0.50, Vector3(s * 1.1, 0.9, 0))
		_blades[n].transform = _parts["Fan" + side].transform * Transform3D(Basis(Vector3.BACK, _spin * -s), Vector3.ZERO)
		_blend("Mast" + side, _k(0.5, 0.95), body * _at(s * 0.60, -0.1, -0.2), 0.45)
		_blend("Pec" + side, _k(0.1, 0.6), body * _at(s * 0.80, -0.42, 0.62, 0.10 + 0.22 * _bend_ * s, s * 0.12, s * (-0.34 + 0.09 * sin(_stroke * 0.5) - 0.25 * _rage)), 1.12, Vector3(s * 0.6, 0.2, 0), Vector3(s * 0.55, -0.35, -0.3), 0.55)
		# the decks and the cushion roll out of its flanks
		_blend("Saddle" + side, _k(0.35, 0.85), body * _at(s * 0.40, 0.74, -0.25, 0, 0, s * -0.50), 0.66, Vector3(s * 0.7, 0.8, 0))
		_blend("DeckA" + side, _k(0.15, 0.7), _at(s * 0.30, -0.25, 0.35), 0.45, Vector3(s * 0.9, 0.5, 0.4))
		_blend("DeckB" + side, _k(0.2, 0.75), _at(s * 0.30, -0.25, 0.0), 0.45, Vector3(s * 1.0, 0.4, 0))
		_blend("DeckC" + side, _k(0.15, 0.7), _at(s * 0.30, -0.25, -0.35), 0.45, Vector3(s * 0.9, 0.5, -0.4))
		_blend("SkirtA" + side, _k(0.3, 0.9), _at(s * 0.30, -0.45, 0.35), 0.30, Vector3(s * 0.7, -0.3, 0.6))
		_blend("SkirtB" + side, _k(0.4, 1.0), _at(s * 0.30, -0.45, 0.0), 0.30, Vector3(s * 0.9, -0.3, 0))
		_blend("SkirtC" + side, _k(0.3, 0.9), _at(s * 0.30, -0.45, -0.35), 0.30, Vector3(s * 0.7, -0.3, -0.6))
		# the cushion breathes
		if shape > 0.9:
			var swell := 1.0 + 0.025 * sin(_time * 21.0 + s) + 0.10 * _sink + 0.12 * _puff
			for part: String in ["SkirtA", "SkirtB", "SkirtC"]:
				_parts[part + side].scale.y = swell
	_blend("Hull", _k(0.1, 0.6), _at(0, -0.15, -0.05), 0.26)
	_blend("Cabin", _k(0.15, 0.7), _at(0, 0.0, 0.0), 0.50, Vector3(0, 0.9, 0))
	_blend("Glass", _k(0.3, 0.8), _at(0, 0.15, 0.1), 0.48, Vector3(0, 1.1, 0))


func pose(k: float, hanging := false) -> void:
	shape = k
	_swing = 0.55 if hanging else 0.3
	_open = 0.35 if k < 0.5 else 0.0
	fold()


# --- every frame ---

func show_at(delta: float, body: HeroBody) -> void:
	super(delta, body)
	shape = move_toward(shape, 1.0 if body.machine else 0.0, delta / CHANGE)
	_sink = maxf(0.0, _sink - delta * 1.6)
	_snap = maxf(0.0, _snap - delta * 3.0)
	_rage = maxf(0.0, _rage - delta * 0.9)
	_puff = maxf(0.0, _puff - delta * 1.8)
	_roll_round = maxf(0.0, _roll_round - delta * 1.5)
	_open = move_toward(_open, 1.0 if body.biting() else 0.0, delta * (9.0 if body.biting() else 1.1))
	var fast := body.fast()
	_whirl = lerpf(_whirl, 9.0 + minf(fast, 60.0) * 0.55 + 14.0 * maxf(_rage, _puff), 1.0 - exp(-4.0 * delta))
	_spin = wrapf(_spin + _whirl * delta, 0.0, TAU)
	_stroke = wrapf(_stroke + (3.2 + minf(fast, 60.0) * 0.26) * delta, 0.0, TAU * 2.0)
	_swing = lerpf(_swing, 0.28 + 0.42 * smoothstep(2.0, 30.0, fast), 1.0 - exp(-3.0 * delta))
	_bend_ = lerpf(_bend_, clampf(body.lean, -1.0, 1.0), 1.0 - exp(-6.0 * delta))
	var high := lerpf(HIGH, LOW, smoothstep(0.1, 0.9, shape))
	var up := Vector3.UP
	var ahead := body.front()
	var middle := body.at + Vector3(0, high, 0)
	var roll := 0.0
	var pitch := 0.0
	match body.state:
		"wall":
			up = body.wall
			ahead = body.speed.normalized() if fast > 2.0 else _ahead.slide(up).normalized()
			if ahead.length() < 0.5:
				ahead = Vector3.UP
			middle = body.at + Vector3(0, 1.3, 0) + up * (HIGH - 0.35 - body.wide())
		"swim":  # the back and the fin out of the water
			middle.y = HeroCity.SEA + 0.15 + 0.15 * sin(_time * 2.4)
			roll = body.lean * 0.45
		"air":
			if body.machine:
				pitch = clampf(-body.speed.y * 0.012, -0.35, 0.30)
			else:
				pitch = clampf(-atan2(body.speed.y, maxf(Vector2(body.speed.x, body.speed.z).length(), 9.0)), -1.2, 1.1)
			roll = -body.lean * 0.3
		_:
			if body.machine:
				roll = body.lean * 0.20 * clampf(fast / 20.0, 0.0, 1.0)  # it leans into the bend and slides round it
				pitch = clampf((_was_fast - fast) / maxf(delta, 0.001) * 0.004, -0.12, 0.12)
				var wave := 0.0
				if body.at.y < HeroCity.SEA + 0.5:
					wave = sin(_time * 2.7)
				pitch += 0.05 * wave
				middle.y += 0.10 * wave + 0.05 * sin(_time * 5.0)
				var nose := maxf(body.city.ground(body.at.x + ahead.x * 2.4, body.at.z + ahead.z * 2.4, body.at.y + 1.8), HeroCity.SEA)
				var tail := maxf(body.city.ground(body.at.x - ahead.x * 2.4, body.at.z - ahead.z * 2.4, body.at.y + 1.8), HeroCity.SEA)
				if absf(nose - tail) < 3.0:
					pitch -= atan2(nose - tail, 4.8)
					middle.y += maxf(0.0, (nose + tail) / 2.0 - body.at.y) * 0.8
			else:
				roll = body.lean * 0.45
				middle.y += 0.16 * sin(_time * 1.9)
	_was_fast = fast
	pitch -= 0.30 * sin(_puff * PI) * shape
	var turned := _stand(delta, up, ahead, roll, pitch, 14.0)
	if body.state == "air":
		_pitch = lerpf(_pitch, pitch, 1.0 - exp(-10.0 * delta))
	var round_ := TAU * smoothstep(0.0, 1.0, 1.0 - _roll_round) if _roll_round > 0.0 else 0.0
	global_transform = Transform3D(turned * Basis(Vector3.BACK, _roll + round_) * Basis(Vector3.RIGHT, _pitch), middle - _up * 0.45 * sin(_sink * PI))
	fold()
	_fresh = false
