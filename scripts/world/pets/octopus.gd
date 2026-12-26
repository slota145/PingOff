extends SeaPet
## The octopus: bobs in the water, sits at the edge of the ice, plays with snowballs, changes its colour. Its arms are bones, three in each.
## Tapped: juggles fast, or blows bubbles and shines in all the colours of the rainbow.

const NEED := 0.48
const HOME := Rect2(2.0, 0.9, 3.4, 2.3)
const ALL := Rect2(0.2, -0.4, 6.6, 4.0)
const BALLS := 3
const INK: Array[Color] = [Color("#8a6cff"), Color("#5fd0ff"), Color("#ff8fd0")]

enum Doing { REST, SWIM, SIT }

var _doing := Doing.REST
var _left := 3.0
var _face := 0.0
var _juggle := 0.0
var _fast := false
var _throw := 0.0
var _rainbow := 0.0
var _colour := 0.0
var _colour_goal := 0.0
var _colour_left := 0.0
var _shown := Vector2.ZERO
var _pop := 0.0
var _flat := 0.0
var _trick := 0
var _depth := 1.0
var _look := Vector2.ZERO
var _balls: Array[MeshInstance3D] = []
var _looks: Array[ShaderMaterial] = []
var _bones: Skeleton3D
## Numbers of the bones in the skeleton, arm by arm.
var _order := PackedInt32Array()
## For every bone: how it rests, and (in its own space) the axes that curl it up and swing it to the side.
var _straight: Array[Quaternion] = []
var _curl: Array[Vector3] = []
var _side: Array[Vector3] = []
## The present bend of every arm: three curls and a swing.
var _arms: Array[Vector4] = []


func setup() -> void:
	super()
	swimmer = true
	radius = 0.42
	tall = 0.62
	hub = Vector3(0, 0.12, 0)
	_find_bones()
	_paint()
	var snow := Puff.ball(Color("#f7fbff"), 0.062)
	(snow.material as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	for i in BALLS:
		var ball := MeshInstance3D.new()
		ball.mesh = snow
		ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ball.hide()
		add_child(ball)
		_balls.append(ball)
	position = free_water(HOME, NEED + 0.05)
	_face = randf_range(-0.4, 0.4)
	rotation.y = _face
	_pose(0.0)


func _find_bones() -> void:
	_bones = model.find_children("*", "Skeleton3D", true, false)[0]
	_arms.resize(8)
	for i in 8:
		var from := _bones.get_bone_global_rest(_bones.find_bone("Arm%da" % i)).origin
		var to := _bones.get_bone_global_rest(_bones.find_bone("Arm%db" % i)).origin
		var out := (to - from).slide(Vector3.UP).normalized()
		for joint: String in ["a", "b", "c"]:
			var bone := _bones.find_bone("Arm%d%s" % [i, joint])
			var own := _bones.get_bone_global_rest(bone).basis.orthonormalized().inverse()
			_order.append(bone)
			_straight.append(_bones.get_bone_rest(bone).basis.get_rotation_quaternion())
			_curl.append((own * out.cross(Vector3.UP)).normalized())
			_side.append((own * Vector3.UP).normalized())


## The skin in a shader that can turn the colours.
func _paint() -> void:
	for mesh: MeshInstance3D in [_parts["Head"], _parts["Arms"]]:
		var look := ShaderMaterial.new()
		look.shader = preload("res://assets/shaders/octopus.gdshader")
		look.set_shader_parameter("skin", (mesh.mesh.surface_get_material(0) as StandardMaterial3D).albedo_texture)
		mesh.set_surface_override_material(0, look)
		_looks.append(look)


func arrive(from: Vector3) -> void:
	super(from)
	_leap.tween_callback(func() -> void: wet(position, 40, 4.5, -7.0))


func _process(delta: float) -> void:
	super(delta)
	if leaping():
		_pose(delta)


func live(delta: float) -> void:
	if moved_out(NEED):
		return
	_left -= delta
	match _doing:
		Doing.REST:
			_rest_here(delta)
		Doing.SWIM:
			if swim(delta, 0.35 + 0.75 * maxf(0.0, sin(time * 4.2)), 2.2) or _left < 0.0:
				_doing = Doing.REST
				_left = randf_range(6.0, 13.0)
				_face = randf_range(-0.5, 0.5)
		Doing.SIT:
			_sit(delta)
	if _doing != Doing.SIT and swimmer and not leaping():
		keep_clear(delta, NEED)
	if not unseen:
		_pose(delta)


func _rest_here(delta: float) -> void:
	turn_to(to_player() + (0.0 if _juggle > 0.0 else _face), delta, 2.5)
	if busy():
		return
	_play_alone()
	if _left > 0.0 and under < 0.5:
		return
	if randf() < 0.35 and not quiet() and under < 0.1:
		var pair := sea.shore(enclosure.map, -1, position)
		if not pair.is_empty() and pair[0].distance_to(position) < 3.0 and _nobody(pair[2], 1.1):
			_doing = Doing.SIT
			_left = randf_range(9.0, 16.0)
			# right at the edge, the arms over the water
			swimmer = false
			wet(position, 20)
			sound("boing", -14.0, 1.4)
			leap(pair[2], 0.75)
			return
	_doing = Doing.SWIM
	_left = 9.0
	swim_to(free_water(HOME if randf() < 0.7 else ALL, NEED + 0.05), NEED)


## On the ice, close to the water; back with a splash when somebody comes too near.
func _sit(delta: float) -> void:
	turn_to(to_player() + (0.0 if _juggle > 0.0 else _face), delta, 2.5)
	if not busy():
		_play_alone()
	if enclosure.egg.active or enclosure.care.who != null or not _nobody(position, 0.85) or (_left < 0.0 and not busy()):
		_dive()


func _dive() -> void:
	_doing = Doing.REST
	_left = randf_range(5.0, 10.0)
	swimmer = true
	leap(sea.near(position, NEED + 0.1), 0.65)
	_leap.tween_callback(func() -> void: wet(position, 34, 4.0))


func _nobody(there: Vector3, far: float) -> bool:
	for who in enclosure.residents:
		if who.position.distance_to(there) < far:
			return false
	for pet in enclosure.pets:
		if pet != self and pet.position.distance_to(there) < far:
			return false
	return true


func leap(to: Vector3, seconds := 0.8) -> void:
	if not swimmer and _doing == Doing.SIT and enclosure.map.height_at(to) > -0.3 and position.y > -0.3:
		_dive()  # asked to make room on the snow: into the water
		return
	super(to, seconds)


func busy() -> bool:
	return _juggle > 0.0 or _rainbow > 0.0


func _play_alone() -> void:
	if quiet() or unseen or under > 0.1:
		return
	var luck := randf()
	if luck < 0.0016:
		_start_juggling(4.0, false)
	elif luck < 0.0045 and _colour_left <= 0.0:
		_colour_goal = [0.10, 0.45, 0.62, 0.82].pick_random()
		_colour_left = 3.5


# --- its numbers ---

func play() -> void:
	joy = 2.6
	_pop = 1.0
	_trick += 1
	if _trick % 2 == 1:
		sound("boing", -13.0, 1.5)
		_start_juggling(4.2, true)
		return
	sound("bubbles", -9.0, 1.1)
	_juggle = 0.0
	_rainbow = 4.0
	for i in INK.size():
		Puff.burst(enclosure, position + Vector3(0, 0.25, 0.1), 14, 75.0, 2.2, INK[i], 0.075, 1.5, Vector3.UP, 0.5)


func _start_juggling(seconds: float, fast: bool) -> void:
	_juggle = seconds
	_fast = fast
	_throw = 0.0


func _pose(delta: float) -> void:
	blink(delta)
	var soft := 1.0 - exp(-7.0 * delta) if delta > 0.0 else 1.0
	_depth = lerpf(_depth, 1.0 if position.y < -0.3 else 0.0, soft)
	_pop = maxf(0.0, _pop - delta * 1.6)
	var swimming := _doing == Doing.SWIM and not leaping()
	_flat = lerpf(_flat, 1.0 if swimming else 0.0, soft * 0.6)
	var push := maxf(0.0, sin(time * 4.2))
	# the whole body: bobs, squashes, leans into the way
	var squash := 1.0 + sin(time * 2.1) * 0.025 + sin(_pop * PI * 3.0) * 0.20 * _pop + _flat * (push - 0.4) * 0.10
	if leaping():
		squash = 1.12
	hold(Basis(Vector3.RIGHT, _flat * 0.62 - (1.0 - _flat) * 0.24) * Basis(Vector3.BACK, sin(time * 1.4) * 0.05),
		Vector3(0, 0.12 + _depth * (-0.05 + sin(time * 1.6) * 0.03 - under * 1.0), 0))
	var who := friend(3.0)
	var there := glance(who.position + Vector3(0, 0.9, 0), 0.45, 0.6) if who and _juggle <= 0.0 else Vector2(sin(time * 0.5) * 0.25, 0)
	_look = _look.lerp(there, soft * 0.4)
	bend("Head", Vector3(-_look.y * 0.5 + sin(time * 1.3) * 0.04, _look.x, sin(time * 1.7) * 0.05), Vector3.ZERO, Vector3(1.0 / sqrt(squash), squash, 1.0 / sqrt(squash)))
	_juggle_balls(delta)
	_colours(delta)
	for i in 8:
		var wave := time * 1.9 + i * 0.85
		var goal := Vector4(0.16 * sin(wave) + 0.10, 0.22 * sin(wave - 0.8), 0.40 * sin(wave - 1.6) + 0.15, 0.16 * sin(wave * 0.6))
		if i == 0 or i == 7:  # those in front stay low: the face is behind them
			goal -= Vector4(0.22, 0.25, 0.10, 0.0)
		if _flat > 0.1:  # all together, like a little umbrella
			goal = goal.lerp(Vector4(-0.75 + 0.7 * push, -0.35 + 0.3 * push, -0.6 + 0.5 * push, 0.0), _flat)
		if leaping():
			goal = Vector4(-0.25, 0.3, 0.6 * sin(time * 16.0 + i), 0.2)
		if _rainbow > 0.0:
			goal = Vector4(0.45 + 0.35 * sin(time * 9.0 + i * 1.6), 0.25, 0.5 * sin(time * 9.0 + i * 1.6 - 1.0), 0.25 * sin(time * 5.0))
		elif _juggle > 0.0 and i in [1, 2, 5, 6]:  # the arms at the sides throw
			var beat := sin(_throw * TAU * 1.5 + (0.0 if i < 4 else PI))
			goal = Vector4(0.62 + 0.26 * beat, 0.30 + 0.2 * beat, -0.5, -0.25 if i in [1, 5] else 0.25)
		_arms[i] = _arms[i].lerp(goal, minf(1.0, soft * 2.0))
		for k in 3:
			var bone := i * 3 + k
			var turn := Quaternion(_curl[bone], _arms[i][k])
			if k == 0:
				turn = Quaternion(_side[bone], _arms[i].w) * turn
			_bones.set_bone_pose_rotation(_order[bone], _straight[bone] * turn)


## Three balls go round: high over the head, and low back from hand to hand.
func _juggle_balls(delta: float) -> void:
	_juggle -= delta
	var on := _juggle > 0.0
	_throw += delta * (1.05 if _fast else 0.62)
	var size := smoothstep(0.0, 0.25, _juggle)
	for i in BALLS:
		_balls[i].visible = on
		if not on:
			continue
		var t := fposmod(_throw + float(i) / BALLS, 1.0)
		var x := 0.0
		var y := 0.0
		if t < 0.68:
			var q := t / 0.68
			x = lerpf(-0.46, 0.46, q)
			y = 0.40 + 4.0 * q * (1.0 - q) * (0.95 if _fast else 0.75)
		else:
			var q := (t - 0.68) / 0.32
			x = lerpf(0.46, -0.46, q)
			y = 0.40 - sin(q * PI) * 0.14
		_balls[i].position = Vector3(x, y - 0.10 * _depth, 0.10 - 0.22 * sin(t * TAU))
		_balls[i].scale = Vector3.ONE * size


func _colours(delta: float) -> void:
	_colour_left -= delta
	if _colour_left <= 0.0:
		_colour_goal = 0.0
	_colour = lerpf(_colour, _colour_goal, 1.0 - exp(-4.0 * delta)) if absf(_colour - _colour_goal) > 0.002 else _colour_goal
	_rainbow = maxf(0.0, _rainbow - delta)
	var now := Vector2(_colour, clampf(_rainbow, 0.0, 1.0))
	if now != _shown:
		_shown = now
		for look in _looks:
			look.set_shader_parameter("hue", now.x)
			look.set_shader_parameter("rainbow", now.y)
