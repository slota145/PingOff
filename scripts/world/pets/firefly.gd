extends Floater
## A firefly: a little warm light that circles round heads and hangs about sleepily. Tapped: writes a glowing heart in the air.

const DOTS := 44

var _wings: Array[Limb] = []
var _legs: Array[Limb] = []
var _arms: Array[Limb] = []
var _feelers: Array[Limb] = []
var _halo: Sprite3D
var _writing: MultiMeshInstance3D
## Age of the heart in the air; negative = there is none.
var _written := -1.0
var _middle := Vector3.ZERO
var _angle := 0.0
static var _light: GradientTexture2D


func setup() -> void:
	radius = 0.26
	tall = 0.36
	high = 1.75
	gait = 0.9
	super()


func parts() -> void:
	super()
	for side: String in ["L", "R"]:
		for name_: String in ["Wing", "Low"]:
			_wings.append(limb(name_ + side))
		_arms.append(limb("Arm" + side))
		_legs.append(limb("Leg" + side))
		_feelers.append(limb("Feeler" + side))
	if _light == null:
		_light = GradientTexture2D.new()
		_light.width = 64
		_light.height = 64
		_light.fill = GradientTexture2D.FILL_RADIAL
		_light.fill_from = Vector2(0.5, 0.5)
		_light.fill_to = Vector2(1.0, 0.5)
		var gradient := Gradient.new()
		gradient.set_color(0, Color(1.0, 0.86, 0.40, 0.75))
		gradient.set_color(1, Color(1.0, 0.80, 0.30, 0.0))
		gradient.add_point(0.45, Color(1.0, 0.84, 0.38, 0.26))
		_light.gradient = gradient
	_halo = Sprite3D.new()
	_halo.texture = _light
	_halo.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_halo.pixel_size = 0.0125
	_halo.position = Vector3(0, tall / 2.0 - 0.04, -0.12)
	_halo.render_priority = -1
	add_child(_halo)
	_writing = MultiMeshInstance3D.new()
	_writing.multimesh = MultiMesh.new()
	_writing.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_writing.multimesh.mesh = Puff.ball(Color("#ffd84a"), 0.036)
	_writing.multimesh.instance_count = DOTS
	_writing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_writing.top_level = true
	add_child(_writing)
	_writing.hide()


func whim() -> void:
	var roll := randf()
	friend = _somebody() if roll < 0.45 else null
	if friend:
		begin("circle", randf_range(6.0, 10.0))
	elif roll < 0.60:
		begin("loop", 2.4)
	elif roll < 0.82:
		go_and(_somewhere(), gait, "look", 2.0)
	else:
		go_and(_somewhere(), gait, "rest", randf_range(10.0, 18.0))


func trick() -> void:
	begin("heart", 5.0)
	_middle = position + Vector3(0, 0.15, 0)
	_middle.y = maxf(_middle.y, 1.9)
	_goal = position
	_written = -1.0


## The curve of a heart, t = 0..1 from the notch round and back.
func _heart(t: float) -> Vector3:
	var a := t * TAU
	return Vector3(pow(sin(a), 3.0) * 0.52, (13.0 * cos(a) - 5.0 * cos(2.0 * a) - 2.0 * cos(3.0 * a) - cos(4.0 * a)) / 16.0 * 0.52, 0)


func live(delta: float) -> void:
	if _written >= 0.0:
		_written += delta
	match doing:
		"circle":
			if _with_friend():
				_angle += delta * 2.3
				ease_ = 2.6
				_goal = friend.position + Vector3(cos(_angle) * 0.62, friend.touch_height + 0.36 + 0.16 * sin(_angle * 1.7), sin(_angle) * 0.62)
			else:
				friend = null
				begin("idle", 1.0)
				_goal = _air(position)
		"heart":
			if clock < 2.6:
				_goal = _middle + _heart(smoothstep(0.0, 1.0, clampf((clock - 0.35) / 2.0, 0.0, 1.0)))
				position = position.lerp(_goal, 1.0 - exp(-16.0 * delta))
				_drift = Vector3.ZERO
			else:
				_goal = _middle + Vector3(0, 0.02, 0.12)
				ease_ = 1.4
	if doing in ["idle", "look", "rest"] and not going() and absf(_goal.y - _air(_goal).y) > 0.4:
		_goal = _air(_goal)
	super(delta)


func pose(_step_: float) -> void:
	var beat_ := sin(time * 46.0)
	quick = 40.0 if doing != "rest" else 18.0
	whole.to_shift = Vector3(0, 0.035 * sin(time * 2.3), 0)
	whole.to_turn = Vector3(clampf(_drift.length() * 0.16, 0.0, 0.4), 0, -clampf(_drift.x * 0.16, -0.35, 0.35))
	head.to_turn = Vector3(_gaze.y - whole.to_turn.x * 0.7, _gaze.x * 0.8, 0.08 * sin(time * 1.3))
	if doing == "rest":
		beat_ = sin(time * 20.0) * 0.6
		eyes = "shut" if clock > 1.0 else "open"
		head.to_turn = Vector3(0.22, 0, 0.12)
	for i in 4:
		var s := 1.0 if i < 2 else -1.0
		_wings[i].to_turn = Vector3(0, s * (0.55 * beat_ + 0.25), s * 0.12 * beat_)
	for i in 2:
		var s := 1.0 - 2.0 * i
		_arms[i].to_turn = Vector3(0.12 * sin(time * 2.6 + i), 0, 0)
		_legs[i].to_turn = Vector3(0.25 * sin(time * 2.1 + i * 1.3) + whole.to_turn.x, 0, 0)
		_feelers[i].to_turn = Vector3(0.12 * sin(time * 2.8 + i), 0, s * 0.08 * sin(time * 1.9 + i * 2.0))
	var bright := 0.80 + 0.20 * sin(time * 2.2)
	match doing:
		"loop":
			whole.put(Vector3(-TAU * smoothstep(0.3, 1.8, clock), 0, 0), Vector3(0, 0.35 * (1.0 - cos(TAU * smoothstep(0.3, 1.8, clock))) * 0.5, 0))
			eyes = "happy"
		"heart":
			bright = 1.2
			_arms[1].to_turn = Vector3(-1.5, 0, 0) * hump(0.1, 0.3, 2.4, 2.7)  # writes with one hand
			eyes = "happy" if clock > 2.5 else "open"
			if clock > 2.5:
				for i in 2:
					_arms[i].to_turn = Vector3(-1.2, 0, 0.6 * (1.0 - 2.0 * i))
			if passed(0.35):
				_written = 0.0
				_writing.global_transform = Transform3D(Basis.IDENTITY, _middle - Vector3(0, 0, 0.05) + Vector3(0, tall / 2.0, 0))
				say("crystal", -13.0, 1.6)
			if passed(2.4):
				say("bell", -17.0, 1.7)
		"rest":
			bright = 0.55 + 0.15 * sin(time * 1.4)
		"leap":
			eyes = "happy"
	_halo.scale = Vector3.ONE * bright
	_show_heart()


## Dots light up behind the pen, beat like a heart and go out one after another.
func _show_heart() -> void:
	if _written < 0.0 or _written > 4.6:
		if _writing.visible:
			_writing.hide()
			_written = -1.0
		return
	_writing.show()
	var pen := smoothstep(0.0, 1.0, clampf(_written / 2.0, 0.0, 1.0))
	var throb := 1.0 + 0.10 * maxf(0.0, sin((_written - 2.1) * 9.0)) * float(_written > 2.1)
	for i in DOTS:
		var t := float(i) / DOTS
		var size := 0.0 if t > pen else clampf((pen - t) * 14.0, 0.2, 1.0) * (1.0 - smoothstep(0.0, 0.6, _written - 3.4 - t * 0.6))
		_writing.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * maxf(size, 0.001) * (0.85 + 0.25 * sin(_written * 11.0 + i * 2.1))), _heart(t) * throb))


func leave(what: String) -> void:
	if what == "loop":
		whole.put(Vector3.ZERO, Vector3.ZERO)
