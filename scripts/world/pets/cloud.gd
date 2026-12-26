extends Floater
## A cloud with a face: floats over the bay and makes shade for somebody. Tapped: laughs and lets it snow, sometimes under a small rainbow.

var _arms: Array[Limb] = []
var _mouth: Limb
var _snow: CPUParticles3D
var _bow: PetRainbow
var _colours := false


func setup() -> void:
	radius = 0.48
	tall = 0.62
	high = 1.95
	gait = 0.55
	super()


func parts() -> void:
	head = limb("Mouth")
	_mouth = head
	for side: String in ["L", "R"]:
		_arms.append(limb("Arm" + side))
	_snow = CPUParticles3D.new()
	_snow.mesh = Puff.ball(Color.WHITE, 0.032)
	_snow.amount = 60
	_snow.lifetime = 2.1
	_snow.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_snow.emission_box_extents = Vector3(0.36, 0.02, 0.14)
	_snow.direction = Vector3.DOWN
	_snow.spread = 18.0
	_snow.initial_velocity_min = 0.4
	_snow.initial_velocity_max = 0.8
	_snow.gravity = Vector3(0, -0.45, 0)
	_snow.scale_amount_min = 0.5
	_snow.scale_amount_max = 1.3
	_snow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_snow.local_coords = false
	_snow.emitting = false
	_snow.position.y = 0.05
	add_child(_snow)
	_bow = PetRainbow.make(1.7, 0.85, 0.05)
	_bow.position = Vector3(-0.85, 0.32, -0.12)
	add_child(_bow)


func whim() -> void:
	var roll := randf()
	friend = _somebody(randf() < 0.5) if roll < 0.40 else null
	if friend:
		begin("shade", randf_range(8.0, 14.0))
	elif roll < 0.55:
		begin("giggle", 2.2)
	elif roll < 0.80:
		go_and(_somewhere(), gait, "look", 2.5)
	else:
		go_and(_somewhere(), gait, "rest", randf_range(10.0, 18.0))


func trick() -> void:
	_colours = not _colours
	begin("snow", 6.5)
	_goal = position


func live(delta: float) -> void:
	if doing == "shade":
		if _with_friend():
			_goal = _air(friend.position)
			_goal.y = maxf(_goal.y, friend.position.y + friend.touch_height + 0.72)
			ease_ = 1.1
		else:
			friend = null
			begin("idle", 1.5)
	super(delta)


func pose(_step_: float) -> void:
	var puff_ := sin(time * 1.5)
	whole.to_shift = Vector3(0, 0.05 * sin(time * 1.1), 0)
	whole.to_turn = Vector3(0, 0, 0.05 * sin(time * 0.8) - clampf(_drift.x * 0.12, -0.15, 0.15))
	body.to_size = Vector3(1.0 + 0.012 * puff_, 1.0 - 0.012 * puff_, 1.0 + 0.010 * puff_)
	body.to_turn = Vector3(0.22 + _gaze.y * 0.5, _gaze.x * 0.4, 0)  # looks down at everybody
	_mouth.to_size = Vector3(0.8, 0.42, 1.0)
	for i in 2:
		_arms[i].to_turn = Vector3(0, 0, (1.0 - 2.0 * i) * 0.12 * sin(time * 1.5 + i))
	match doing:
		"giggle":
			_laugh(hump(0.0, 0.2, 1.8, 2.1))
		"rest":
			eyes = "shut" if clock > 1.0 else "open"
			_mouth.to_size = Vector3(0.40, 0.35 + 0.15 * sin(time * 1.5), 1.0)
			body.to_size += Vector3(0.02, -0.03 + 0.02 * sin(time * 1.5), 0.02)
		"shade":
			body.to_turn.x = 0.40
			_mouth.to_size = Vector3(0.95, 0.55, 1.0)
		"snow":
			_laugh(hump(0.0, 0.2, 2.2, 2.6))
			body.to_turn.x = 0.30
			if clock > 2.6:
				eyes = "happy"
			if passed(0.3):
				say("bubbles", -20.0, 1.5)
			if passed(0.7):
				say("crystal", -15.0, 0.9)
			if _colours:
				_bow.show_part(smoothstep(1.0, 2.2, clock), 1.0 - smoothstep(5.4, 6.4, clock))
	if _snow.emitting != (doing == "snow" and clock > 0.5 and clock < 4.6):
		_snow.emitting = not _snow.emitting


func _laugh(on: float) -> void:
	var ha := absf(sin(clock * 11.0)) * on
	eyes = "happy" if on > 0.3 else "open"
	_mouth.to_size = Vector3(0.8 + 0.3 * on, 0.42 + 0.75 * on - 0.25 * ha, 1.0)
	body.to_size += Vector3(0.05, -0.05, 0.02) * ha
	whole.to_shift.y += 0.05 * ha
	quick = 20.0
	for i in 2:
		_arms[i].to_turn.z = (1.0 - 2.0 * i) * (0.25 + 0.35 * ha) * on


func leave(_what: String) -> void:
	if _snow:
		_snow.emitting = false
		_bow.hide()
