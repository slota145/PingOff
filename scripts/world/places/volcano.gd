extends Place
## The warm friend of the penguins: they roast fish and marshmallows at the lava, one sits down in the crater and flies out with
## the next burst, one goes round the top on a puff of smoke. A tap: the mountain rumbles, swells and sneezes sparks and confetti.

const SPOTS: Array[String] = ["throw", "roast0", "cloud", "roast1"]
const SMOKE := Color("#fff1ea")
const CONFETTI: Array[Color] = [Color("#ff6fae"), Color("#6fd6ff"), Color("#8ee66b"), Color("#fff07a")]
const RUMBLE := 0.8
## The way of the cloud round the mountain: middle, half width, half depth, height.
const ROUND := Vector4(3.05, 2.75, 3.7, 0.0)

## Who has which spot.
var _taken: Dictionary[String, Resident] = {}
var _mountain: Node3D
var _lava: Array[ShaderMaterial] = []
var _smoke: CPUParticles3D
## Seconds to the burst, and since the last one.
var _fuse := -1.0
var _after := 99.0
var _hot := 0.0
var _shaking := 0.0
var _burps := 5.0
# the cloud one rides on, and the one in the crater: they show as long as somebody uses them
var _cloud: Node3D
var _cloud_used := -9.0
var _nest: Node3D
var _nest_used := -9.0


func _build() -> void:
	seats = 4
	guests = 4
	tall = 4.9
	_mountain = node("Mountain")
	for what: String in ["Lava", "Pool"]:
		var look := ShaderMaterial.new()
		look.shader = preload("res://assets/shaders/lava.gdshader")
		look.set_shader_parameter("speed", 0.55 if what == "Lava" else 0.18)
		(node(what) as MeshInstance3D).material_override = look
		(node(what) as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_lava.append(look)
	_cloud = _make_cloud(1.0)
	_nest = _make_cloud(0.8)
	_nest.position = point("crater") - position + Vector3(0, -0.10, -0.12)
	_smoke = CPUParticles3D.new()
	var ball := Puff.ball(Color(1.0, 0.93, 0.90, 0.34), 0.42)
	(ball.material as StandardMaterial3D).transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_smoke.mesh = ball
	_smoke.amount = 12
	_smoke.lifetime = 3.4
	_smoke.preprocess = 3.0
	_smoke.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	_smoke.emission_sphere_radius = 0.22
	_smoke.direction = Vector3(0.22, 1, 0)
	_smoke.spread = 9.0
	_smoke.gravity = Vector3(0.10, 0, 0)
	_smoke.initial_velocity_min = 0.45
	_smoke.initial_velocity_max = 0.7
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.25))
	grow.add_point(Vector2(0.55, 1.0))
	grow.add_point(Vector2(1, 0.0))
	_smoke.scale_amount_curve = grow
	_smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_smoke.position = point("crater") - position + Vector3(0, 0.1, 0)
	add_child(_smoke)


## A round soft cloud to sit on.
func _make_cloud(size: float) -> Node3D:
	var cloud := Node3D.new()
	var look := StandardMaterial3D.new()
	look.albedo_color = SMOKE
	look.emission_enabled = true
	look.emission = SMOKE
	look.emission_energy_multiplier = 0.18
	for at: Vector4 in [Vector4(0, -0.30, 0, 0.46), Vector4(0.48, -0.32, 0.10, 0.36), Vector4(-0.48, -0.32, 0.08, 0.38), Vector4(0.12, -0.34, 0.48, 0.37),
			Vector4(-0.12, -0.33, -0.48, 0.38), Vector4(0.42, -0.42, -0.36, 0.30), Vector4(-0.40, -0.42, 0.42, 0.30)]:
		var ball := SphereMesh.new()
		ball.radius = at.w * size
		ball.height = ball.radius * 2.0
		ball.radial_segments = 14
		ball.rings = 7
		ball.material = look
		var part := MeshInstance3D.new()
		part.mesh = ball
		part.position = Vector3(at.x, at.y, at.z) * size
		cloud.add_child(part)
	cloud.scale = Vector3.ONE * 0.01
	cloud.hide()
	add_child(cloud)
	return cloud


func _live(delta: float) -> void:
	_after += delta
	if _fuse > 0.0:
		_fuse -= delta
		_shaking = move_toward(_shaking, 1.0, delta * 2.5)
		if _fuse <= 0.0:
			_burst()
	else:
		_shaking = move_toward(_shaking, 0.0, delta * 1.6)
	_hot = maxf(_shaking, move_toward(_hot, 0.0, delta * 0.5))
	for look in _lava:
		look.set_shader_parameter("hot", _hot)
	# swells before the burst, stretches with it, and breathes the rest of the time
	var jelly := exp(-_after * 3.2) * cos(_after * 15.0) * 0.13
	var full := 0.07 * _shaking if _fuse > 0.0 else 0.0
	var breath := 0.006 * sin(_time * 1.3)
	_mountain.scale = Vector3(1.0 + full - jelly * 0.55 - breath, 1.0 - full * 0.5 + jelly + breath, 1.0 + full - jelly * 0.55 - breath)
	_mountain.rotation = Vector3(sin(_time * 47.0), 0, sin(_time * 41.0 + 1.0)) * 0.012 * _shaking
	# a small burp now and then
	_burps -= delta
	if _burps <= 0.0:
		_burps = randf_range(4.0, 8.0)
		puff(point("crater") + Vector3(0, 0.2, 0), 5, 14.0, 3.0, Color("#ffa02e"), 0.09, 1.0)
	_show_cloud(_cloud, _time - _cloud_used < 0.15, delta)
	_show_cloud(_nest, _time - _nest_used < 0.15, delta)


func _show_cloud(cloud: Node3D, wanted: bool, delta: float) -> void:
	var size := move_toward(cloud.scale.y, 1.0 if wanted else 0.01, delta * 3.5)
	cloud.scale = Vector3(size * (1.0 + 0.04 * sin(_time * 3.0)), size, size * (1.0 - 0.04 * sin(_time * 3.0)))
	cloud.visible = size > 0.02


## Rumbles first.
func _light_fuse() -> void:
	if _fuse > 0.0:
		return
	_fuse = RUMBLE
	sound("rumble", -7.0, 1.25)


func _burst() -> void:
	_after = 0.0
	var top := point("crater") + Vector3(0, 0.35, 0)
	sound("snow_boom", -5.0, 0.9)
	sound("confetti", -9.0)
	puff(top, 26, 17.0, 7.0, Color("#ff8a1e"), 0.15, 1.7)
	puff(top, 16, 22.0, 6.2, Color("#ffd23c"), 0.11, 1.6)
	for color in CONFETTI:
		puff(top, 9, 30.0, 6.4, color, 0.065, 2.2, Vector3.UP, -5.0)
	puff(top, 9, 40.0, 2.2, SMOKE, 0.28, 1.2, Vector3.UP, 0.6)


func _tapped() -> void:
	_light_fuse()


func _here(what: String) -> bool:
	var who: Resident = _taken.get(what)
	return is_instance_valid(who) and who.toy == id


func _play(who: Resident, hurry: bool) -> void:
	for what: String in _taken.keys():
		if _taken[what] == who or not _here(what):
			_taken.erase(what)
	var free := SPOTS.filter(func(what: String) -> bool: return not _taken.has(what))
	var what: String = free[0] if hurry else free.pick_random()
	_taken[what] = who
	match what:
		"throw": _in_crater(who, hurry)
		"cloud": _on_cloud(who, hurry)
		_: _roast(who, point(what), hurry)


## On foot or, when the player waits, in one leap.
func _come(who: Resident, to: Vector3, hurry: bool) -> void:
	if hurry:
		leap(who, map.free_near(to), 1.0, 0.6)
	else:
		walk(who, to.x - position.x, to.z - position.z)
	enter(who)


# --- roasting ---

func _roast(who: Resident, at: Vector3, hurry: bool) -> void:
	_come(who, at, hurry)
	var to := point("pool") - at
	var angle := atan2(to.x, to.z)
	who.steps.append({"face": angle})
	var fishy := randf() < 0.5
	var raw := Color("#8fc0e0") if fishy else Color("#fffaf2")
	var done := Color("#c98040") if fishy else Color("#d9964e")
	var look := StandardMaterial3D.new()
	look.albedo_color = raw
	who.steps.append({"call": func() -> void:
		who.carried = _stick(look, fishy)
		who.add_child(who.carried)
		sound("click", -12.0, 1.2)})
	var tall_ := who.tall() / 1.6
	var long := randf_range(4.0, 5.5)
	var state := {"burst": false}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if not is_instance_valid(who.carried):
			return true
		var ready := clampf(time / long, 0.0, 1.0)
		var hop := maxf(0.0, sin(clampf(_after / 0.55, 0.0, 1.0) * PI)) if _after < 0.55 else 0.0  # what was that?
		who.position.y = map.height_at(who.position) + hop * 0.45
		who.wings = 0.22 + hop * 0.7
		who.eyes = "open" if hop > 0.0 or time < 0.4 else "happy"
		who.lean = Vector2(0.10, 0.05 * sin(time * 2.0))
		who.carried.position = Vector3(0.0, 0.50 * tall_, 0.36 * tall_)
		who.carried.rotation = Vector3(0.24 + 0.05 * sin(time * 3.0), 0, time * 1.6)
		look.albedo_color = raw.lerp(done, ready)
		if int(time * 1.5) != int((time - delta) * 1.5):
			puff(who.carried.to_global(Vector3(0, 0, 0.9)), 2, 15.0, 0.7, SMOKE, 0.07, 1.0, Vector3.UP, 0.3)
		state.burst = hop > 0.0
		return ready >= 1.0})
	# to the beak, bite by bite
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if not is_instance_valid(who.carried):
			return true
		var up := smoothstep(0.0, 0.35, time)
		var beak_at := who.to_local(who.beak_position())
		var level := Vector3(0.0, 0.50 * tall_, 0.36 * tall_)
		who.carried.position = level.lerp(beak_at + Vector3(0.62, -0.42, 0.42), up)  # the stick turned back: its end at the beak
		who.carried.rotation = Vector3(lerpf(0.24, -0.62, up), lerpf(0.0, -2.36, up), 0)
		var bites := clampi(int((time - 0.5) / 0.55) + 1, 0, 3) if time > 0.5 else 0
		if time > 0.5 and int((time - 0.5) / 0.55) != int((time - delta - 0.5) / 0.55) or (time > 0.5 and time - delta <= 0.5):
			if bites <= 3 and time < 1.9:
				sound("munch", -9.0, who.pitch * 1.1)
				puff(who.beak_position(), 5, 60.0, 1.4, done, 0.04)
		(who.carried.get_node("Treat") as Node3D).scale = Vector3.ONE * maxf(0.01, 1.0 - 0.34 * bites)
		who.beak = 0.5 + 0.5 * sin(time * 16.0) if time > 0.45 else 0.0
		who.eyes = "happy"
		return time > 2.2})
	who.steps.append({"call": func() -> void:
		who.beak = 0.0
		if is_instance_valid(who.carried):
			who.carried.queue_free()
		who.carried = null})
	var side := signf(at.x - point("pool").x)
	leave(who, at.x - position.x + side * 0.3, at.z - position.z + 0.5, ["hop", "wobble", "flap", "dance"].pick_random())


## A stick along z with a fish or a marshmallow at the end.
func _stick(look: StandardMaterial3D, fishy: bool) -> Node3D:
	var stick := Node3D.new()
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("#8a5a34")
	var rod := CylinderMesh.new()
	rod.top_radius = 0.022
	rod.bottom_radius = 0.030
	rod.height = 1.0
	rod.radial_segments = 6
	rod.rings = 0
	rod.material = wood
	_put(stick, rod, Vector3(0, 0, 0.42), Vector3(PI / 2.0, 0, 0))
	var treat := Node3D.new()
	treat.name = "Treat"
	treat.position.z = 0.88
	stick.add_child(treat)
	if fishy:
		var body := SphereMesh.new()
		body.radius = 0.13
		body.height = 0.26
		body.radial_segments = 10
		body.rings = 6
		body.material = look
		_put(treat, body, Vector3.ZERO, Vector3.ZERO, Vector3(0.55, 1.0, 1.55))
		var tail := CylinderMesh.new()
		tail.top_radius = 0.02
		tail.bottom_radius = 0.13
		tail.height = 0.16
		tail.radial_segments = 6
		tail.rings = 0
		tail.material = look
		_put(treat, tail, Vector3(0, 0, 0.24), Vector3(-PI / 2.0, 0, 0), Vector3(0.4, 1.0, 1.0))
		var black := StandardMaterial3D.new()
		black.albedo_color = Color("#22252e")
		for side: float in [-1.0, 1.0]:
			var eye := SphereMesh.new()
			eye.radius = 0.022
			eye.height = 0.044
			eye.radial_segments = 6
			eye.rings = 3
			eye.material = black
			_put(treat, eye, Vector3(side * 0.062, 0.03, -0.12))
	else:
		for i in 2:
			var soft := CylinderMesh.new()
			soft.top_radius = 0.12
			soft.bottom_radius = 0.12
			soft.height = 0.17
			soft.radial_segments = 12
			soft.rings = 0
			soft.material = look
			_put(treat, soft, Vector3(0, 0, -0.11 + 0.20 * i), Vector3(PI / 2.0, 0, 0))
	return stick


func _put(to: Node3D, mesh: Mesh, at: Vector3, turn := Vector3.ZERO, size := Vector3.ONE) -> void:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.position = at
	part.rotation = turn
	part.scale = size
	to.add_child(part)


# --- out of the crater ---

func _in_crater(who: Resident, hurry: bool) -> void:
	_come(who, spot(-2.6, 1.3), hurry)
	for i in 3:
		leap(who, point("climb%d" % i), 0.55, 0.42)
	leap(who, point("edge"), 0.6, 0.45)
	# down there it is warm and soft
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		_nest_used = _time
		who.rotation.y = lerp_angle(who.rotation.y, 0.6, 1.0 - exp(-10.0 * delta))
		who.wings = 0.3 + 0.3 * sin(time * 15.0)
		who.eyes = "happy"
		return time > 0.7})
	var nest := point("crater") + Vector3(0, -0.16, -0.12)
	var hop := {"from": Vector3.ZERO, "lit": false}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		_nest_used = _time
		if time <= delta * 1.5:
			hop.from = who.position
		var t := clampf(time / 0.45, 0.0, 1.0)
		who.position = (hop.from as Vector3).lerp(nest, t) + Vector3.UP * sin(t * PI) * 0.6
		who.rotation.y = lerp_angle(who.rotation.y, 0.0, 1.0 - exp(-10.0 * delta))
		if t < 1.0:
			who.wings = 0.7
			return false
		# sits, sighs, and then it starts to rumble
		if time > 1.5 and not hop.lit:
			hop.lit = true
			_light_fuse()
			who.quack()
		who.wings = 0.12 + (0.8 if hop.lit else 0.0)
		who.eyes = "open" if hop.lit else "happy"
		who.position += Vector3(sin(_time * 43.0), 0.0, cos(_time * 37.0)) * 0.03 * _shaking
		who.position.y += 0.05 * sin(time * 4.0)
		return (hop.lit and _fuse <= 0.0) or time > 4.0})
	var turns := [1, -1, 2].pick_random() as int
	var way := {"from": Vector3.ZERO, "to": Vector3.ZERO}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			way.from = who.position
			way.to = map.free_near(spot(randf_range(-1.6, -0.6), 1.75))
			sound("boing", -6.0, 0.9)
			sound("glide", -12.0)
		var t := clampf(time / 1.55, 0.0, 1.0)
		var from: Vector3 = way.from
		var to: Vector3 = way.to
		var foot := from.lerp(to, t) + Vector3.UP * 4.0 * 2.7 * t * (1.0 - t)
		who.eyes = "happy"
		who.wings = 0.85
		who.rotation.y = lerp_angle(0.0, atan2(to.x - from.x, to.z - from.z), t)
		who.rotation.x = turns * TAU * smoothstep(0.08, 0.72, t)
		var centre := Vector3(0, who.tall() * 0.45, 0)
		who.position = foot + centre - who.basis.orthonormalized() * centre
		if t > 0.74:
			who.stance = "belly"
		return t >= 1.0})
	# plump into the snow, and a little further on the belly
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			who.rotation.x = 0.0
			sound("snow_boom", -8.0, 1.3)
			puff(who.position + Vector3(0, 0.15, 0), 34, 75.0, 3.8, Color("#f4faff"), 0.10)
		who.stance = "belly"
		who.eyes = "happy"
		who.wings = 0.4
		var go := 2.4 * exp(-time * 3.4) * delta
		var next := who.position + Vector3(sin(who.rotation.y), 0, cos(who.rotation.y)) * go
		if map.is_free(next):
			who.position = next
		who.position.y = map.height_at(who.position)
		return time > 1.5})
	who.steps.append({"call": func() -> void:
		who.stance = "stand"
		who.quack()})
	leave(who, -1.0, 2.5, ["shake", "dance", "hop"].pick_random())


# --- round the top on a puff of smoke ---

func _on_cloud(who: Resident, hurry: bool) -> void:
	var start := spot(-3.1, 1.5)
	_come(who, start, hurry)
	var top := point("crater")
	var middle := _mountain.global_position
	var at := {"foot": Vector3.ZERO, "angle": 0.0}
	who.steps.append({"face": 0.7})
	# a puff leaves the crater and comes down to it
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			at.foot = who.position
			sound("whistle", -18.0, 0.8)
			_cloud.position = top - position
		_cloud_used = _time
		var t := smoothstep(0.0, 1.0, time / 1.3)
		var to := (at.foot as Vector3) + Vector3(0, 0.35, 0)
		_cloud.position = top.lerp(to, t) + Vector3.UP * sin(t * PI) * 1.3 - position
		who.wings = 0.5 * t
		# it takes the penguin from below
		who.position = (at.foot as Vector3) + Vector3(0, maxf(0.0, _cloud.position.y + position.y - at.foot.y) * smoothstep(0.8, 1.0, t), 0)
		return time > 1.3})
	var long := 7.0
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		_cloud_used = _time
		if time <= delta * 1.5:
			var from := who.position - middle
			at.foot = who.position
			at.angle = atan2(from.z / ROUND.y, from.x / ROUND.x)
			sound("rise", -14.0)
		var t := clampf(time / long, 0.0, 1.0)
		var angle: float = at.angle + TAU * smoothstep(0.0, 1.0, t)
		var up := smoothstep(0.0, 0.28, t) * (1.0 - smoothstep(0.74, 1.0, t))
		var circle := middle + Vector3(cos(angle) * ROUND.x, 0, sin(angle) * ROUND.y)
		circle.y = lerpf((at.foot as Vector3).y, middle.y + ROUND.z, up) + 0.10 * sin(time * 2.6)
		var before := who.position
		who.position = (at.foot as Vector3).lerp(circle, smoothstep(0.0, 0.12, t)) if t < 0.12 else circle
		_cloud.position = who.position - position
		var went := who.position - before
		if Vector2(went.x, went.z).length() > 0.004:
			who.rotation.y = lerp_angle(who.rotation.y, atan2(went.x, went.z), 1.0 - exp(-7.0 * delta))
		who.stance = "belly" if t > 0.04 else "stand"
		who.eyes = "happy"
		who.wings = 0.35 + 0.15 * sin(time * 2.0)
		who.lean.y = 0.10 * sin(time * 1.7)
		if int(time * 2.5) != int((time - delta) * 2.5):
			puff(who.position - Vector3(sin(who.rotation.y), 0.2, cos(who.rotation.y)) * 0.7, 2, 40.0, 0.5, SMOKE, 0.12, 0.9, Vector3.UP, 0.2)
		return t >= 1.0})
	# pop!
	who.steps.append({"call": func() -> void:
		_cloud.hide()
		_cloud.scale = Vector3.ONE * 0.01
		_cloud_used = -9.0
		who.stance = "stand"
		who.lean = Vector2.ZERO
		sound("boing", -8.0, 1.3)
		puff(who.position - Vector3(0, 0.2, 0), 22, 180.0, 2.6, SMOKE, 0.17, 0.8, Vector3.UP, 0.0)})
	leave(who, -2.4, 2.0, ["spin", "flap", "wave"].pick_random())
