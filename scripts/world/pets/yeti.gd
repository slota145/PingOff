extends Buddy
## A small yeti: walks clumsily, waves, makes snowballs. Tapped: beats its chest and jumps so that the penguins near by hop up too.

const STRIDE := 0.42

var _arms: Array[Limb] = []
var _feet: Array[Limb] = []
var _ball: MeshInstance3D


func setup() -> void:
	radius = 0.50
	tall = 1.15
	gait = 0.5
	super()


func parts() -> void:
	super()
	for side: String in ["L", "R"]:
		_arms.append(limb("Arm" + side))
		_feet.append(limb("Foot" + side))
	_ball = MeshInstance3D.new()
	var round_ := SphereMesh.new()
	round_.radius = 0.15
	round_.height = 0.30
	round_.radial_segments = 14
	round_.rings = 8
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#eef5fd")
	look.roughness = 0.9
	round_.material = look
	_ball.mesh = round_
	add_child(_ball)
	_ball.hide()


func whim() -> void:
	var roll := randf()
	if roll < 0.24:
		begin("build", 6.0)
	elif roll < 0.42:
		begin("wave", 3.0)
	elif roll < 0.56 and visit():
		pass
	elif roll < 0.78:
		rest_somewhere("build", 5.5)
	else:
		rest_somewhere("rest", 12.0)


func trick() -> void:
	begin("chest", 4.2)


func rest_somewhere(what := "rest", seconds := 8.0) -> void:
	go_and(nook(enclosure.map.land_at(position)), gait, what, 6.0 if what == "build" else randf_range(0.7, 1.3) * seconds)


func pose(delta: float) -> void:
	var breath := sin(time * 2.0)
	body.to_size = Vector3(1.0 + breath * 0.010, 1.0 + breath * 0.010, 1.0 + breath * 0.015)
	head.to_turn = Vector3(_gaze.y, _gaze.x * 0.8, sin(time * 0.8) * 0.05)
	var step_ := walked / STRIDE * PI
	var roll := sin(step_) * pace
	body.to_turn.z = 0.14 * roll
	body.to_turn.y = 0.12 * cos(step_) * pace
	body.to_shift.y = 0.025 * absf(cos(step_)) * pace
	for i in 2:
		var s := 1.0 - 2.0 * i
		var up := maxf(0.0, s * sin(step_)) * pace  # the foot on the side it leans away from
		_feet[1 - i].to_shift = Vector3(0, 0.07 * up, 0)
		_feet[1 - i].to_turn.x = -0.25 * up
		_feet[i].to_shift.z = 0.10 * cos(step_) * s * pace
		_arms[i].to_turn = Vector3(-0.45 * s * cos(step_) * pace, 0, s * (0.06 + 0.04 * breath + 0.10 * pace))
	match doing:
		"wave":
			face_player(delta)
			_wave()
		"build":
			_build()
		"rest":
			_sit_down()
		"chest":
			face_player(delta)
			_chest()
		"leap":
			quick = 20.0
			for i in 2:
				var s := 1.0 - 2.0 * i
				_arms[i].to_turn = Vector3(0, 0, s * (2.0 + 0.3 * sin(clock * 20.0)))
				_feet[i].to_shift = Vector3(0, 0.03, 0.06 * s)
			eyes = "happy"
	if doing != "build" and _ball.visible:
		_ball.hide()


func _wave() -> void:
	var up := hump(0.1, 0.5, 2.5, 2.9)
	_arms[1].to_turn = Vector3(-0.15, 0, -2.35 + 0.35 * sin(clock * 10.0)) * up
	_arms[0].to_turn.z += 0.10 * up
	body.to_turn.z = 0.07 * sin(clock * 5.0) * up + 0.05 * up
	head.to_turn = Vector3(-0.05, 0, 0.12 * sin(clock * 5.0)) * up
	eyes = "happy" if up > 0.6 else "open"
	quick = 17.0


## Pats a ball together, admires it, throws it up, and it falls on its head.
func _build() -> void:
	var down := hump(0.1, 0.5, 2.6, 3.0)
	var hold_ := hump(0.4, 0.8, 4.0, 4.2)
	var pat := sin(clock * 13.0) * down
	body.to_turn.x = 0.30 * down - 0.05 * hold_ * (1.0 - down)
	head.to_turn = Vector3(0.28 * down - 0.05, 0.10 * sin(clock * 2.5), 0.10 * sin(clock * 2.5))
	for i in 2:
		var s := 1.0 - 2.0 * i
		_arms[i].to_turn = Vector3(-1.05 - 0.12 * pat * s, -0.55 * s, -0.25 * s) * hold_
	quick = 18.0
	var grown := smoothstep(0.4, 2.6, clock)
	var hands := Vector3(0, lerpf(0.42, 0.52, smoothstep(2.6, 3.0, clock)), 0.36 + 0.03 * grown)
	_ball.visible = clock > 0.4 and clock < 5.0
	_ball.scale = Vector3.ONE * maxf(0.05, grown) * Vector3(1, 1 + 0.06 * pat, 1)
	_ball.position = hands
	if clock > 3.9:
		var t := (clock - 3.9) / 1.1
		_ball.position = hands.lerp(Vector3(0, 1.18, 0.05), t) + Vector3(0, sin(t * PI) * 0.95, 0)
		_ball.rotation.x = t * 5.0
		head.to_turn = Vector3(-0.45, 0, 0) * (1.0 - smoothstep(0.85, 1.0, t))
		for i in 2:
			_arms[i].to_turn = Vector3(-2.3, 0, 0.3 * (1.0 - 2.0 * i)) * (1.0 - smoothstep(0.7, 1.0, t))
	if clock > 5.0:  # surprised
		eyes = "shut" if clock < 5.3 else "happy"
		head.to_turn.z = 0.22 * sin((clock - 5.0) * 24.0) * (1.0 - span(5.4, 5.8))
		body.to_shift.y = -0.03 * hump(5.0, 5.05, 5.1, 5.3)
	if passed(0.9) or passed(1.6) or passed(2.3):
		say("dig", -19.0, 1.5)
		glitter(hands, 4, SNOW, 0.9)
	if passed(3.9):
		say("jump", -15.0, 0.9)
	if passed(5.0):
		say("snow_boom", -15.0, 1.5)
		puff(26, Vector3(0, 1.15, 0.05), 2.2)


func _sit_down() -> void:
	body.to_shift = Vector3(0, -0.135, -0.02)
	body.to_turn.x = -0.05
	head.to_turn = Vector3(0.22 + 0.03 * sin(time * 1.5), 0, 0.12)
	for i in 2:
		var s := 1.0 - 2.0 * i
		_feet[i].to_shift = Vector3(0.03 * s, 0.05, 0.14)
		_feet[i].to_turn = Vector3(-1.1, 0.25 * s, 0)
		_arms[i].to_turn = Vector3(-0.55, -0.15 * s, 0.05 * s)
	if clock > 1.4:
		eyes = "shut"


func _chest() -> void:
	var on := hump(0.05, 0.3, 1.8, 2.0)
	var beat_ := sin(clock * 17.0)
	quick = 30.0
	body.to_turn.x = -0.14 * on
	head.to_turn = Vector3(-0.22, 0.10 * beat_, 0) * on
	for i in 2:
		var s := 1.0 - 2.0 * i
		_arms[i].to_turn = Vector3(-1.10 + 0.40 * s * beat_, -0.75 * s, 0.30 * s) * on
	for k in 5:
		if passed(0.3 + k * 0.32):
			say("egg_land", -15.0, 1.15)
	# crouches, up into the air, and the snow shakes
	var low := hump(1.95, 2.2, 2.3, 2.4)
	var t := clampf((clock - 2.35) / 0.7, 0.0, 1.0)
	var up := sin(t * PI)
	var flat := hump(3.02, 3.08, 3.15, 3.4)
	body.to_shift.y = -0.07 * low - 0.06 * flat
	body.to_size = Vector3(1.0 + 0.08 * flat, 1.0 - 0.09 * flat, 1.0 + 0.08 * flat)
	whole.put(Vector3.ZERO, Vector3(0, up * 0.85, 0))
	if up > 0.0:
		for i in 2:
			var s := 1.0 - 2.0 * i
			_arms[i].to_turn = Vector3(0, 0, 2.5 * s * smoothstep(0.0, 0.4, up))
			_feet[i].to_shift = Vector3(0.02 * s, 0.04, 0) * up
	if clock > 1.9:
		eyes = "happy"
	if passed(2.35):
		say("boing", -14.0, 0.8)
	if passed(3.05):
		say("snow_boom", -8.0, 0.85)
		puff(40, Vector3.ZERO, 3.6)
		hop_up(4.5)


func leave(_what: String) -> void:
	whole.to_shift = Vector3.ZERO
	if _ball:
		_ball.hide()
