extends Place
## Penguins hop up the ledges on the right, slide down the waterfall on the belly, splash into the pool, swim, and shake off the water.

const SWIM := Vector2(0.85, 0.45)  # the round in the pool, half axes

## The stations on the way; on each of them there is only one penguin at a time.
enum { LEDGE, SHELF, TOP, FALL, POOL_A, POOL_B }

var _at: Dictionary[int, int] = {}  # who (get_instance_id) is where
var _path := Curve3D.new()  # the bed of the water, in the world
var _bow: ShaderMaterial
var _bright := 0.0
var _rush: AudioStreamPlayer
var _lap := 0.0


func _build() -> void:
	seats = 4
	guests = 3
	rest = 9.0
	tall = 5.8
	for what: String in ["Fall", "Pool"]:
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/waterfall.gdshader")
		look.set_shader_parameter("pool", what == "Pool")
		(node(what) as MeshInstance3D).set_surface_override_material(0, look)
	_bow = ShaderMaterial.new()
	_bow.shader = load("res://assets/shaders/rainbow.gdshader")
	var bow := node("Rainbow") as MeshInstance3D
	bow.set_surface_override_material(0, _bow)
	bow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in range(1, 9):
		var here := point("bed%d" % i) + Vector3(0, 0.12, 0)
		var along := (point("bed%d" % mini(i + 1, 8)) - point("bed%d" % (i - 1))) / 6.0
		_path.add_point(here, -along, along)
	_rush = loop("waterfall", -15.0)
	add_child(_mist())


## White drops that keep jumping where the water lands.
func _mist() -> CPUParticles3D:
	var mist := CPUParticles3D.new()
	mist.mesh = Puff.ball(Color("#f4fdff"), 0.09)
	mist.amount = 26
	mist.lifetime = 0.8
	mist.preprocess = 1.0
	mist.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	mist.emission_box_extents = Vector3(0.75, 0.02, 0.12)
	mist.direction = Vector3(0, 1, 0.5)
	mist.spread = 38.0
	mist.initial_velocity_min = 0.9
	mist.initial_velocity_max = 2.3
	mist.gravity = Vector3(0, -5.5, 0)
	mist.scale_amount_min = 0.4
	mist.scale_amount_max = 1.3
	mist.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mist.position = point("bed8") - position + Vector3(0, 0.12, 0.12)
	return mist


func _process(delta: float) -> void:
	super(delta)
	if not seen and _rush.playing:
		_rush.stop()


func _live(delta: float) -> void:
	if not _rush.playing:
		_rush.play()
	_lap += delta * 1.25
	_bright = move_toward(_bright, 0.0, delta * 0.16)
	_bow.set_shader_parameter("strength", 0.42 + 0.05 * sin(_time * 0.8) + 0.5 * minf(1.0, _bright * 1.5))
	node("Rainbow").scale = Vector3.ONE * (1.0 + 0.10 * smoothstep(0.0, 1.0, _bright))
	for i in 2:
		var foam := node("FoamA" if i == 0 else "FoamB")
		var beat := sin(_time * 5.0 + i * PI)
		foam.scale = Vector3(1.0 + 0.05 * beat, 1.0 + 0.22 * beat, 1.0 + 0.05 * beat)


func _tapped() -> void:
	_bright = 1.0
	sound("crystal", -10.0)
	sound("splash", -12.0, 1.2)
	puff(point("bed8") + Vector3(0, 0.3, 0.3), 30, 55.0, 4.6)


# --- one after another ---

func _taken(station: int, by: Resident) -> bool:
	return users().any(func(who: Resident) -> bool: return who != by and _at.get(who.get_instance_id(), -1) == station)


## Step: waits until the next station is free and takes it.
func _claim(who: Resident, station: int) -> void:
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		if _taken(station, who) or (station == FALL and _taken(POOL_A, who) and _taken(POOL_B, who)):
			if time > 0.3:
				who.eyes = "happy"
				who.wings = 0.25 + 0.25 * sin(time * 9.0)  # cannot wait
			return false
		_at[who.get_instance_id()] = station
		return true})


func _play(who: Resident, _hurry: bool) -> void:
	_at.erase(who.get_instance_id())
	walk(who, 2.75 + randf_range(-0.3, 0.6), 1.0 + randf_range(-0.2, 0.7), 1.5)
	_claim(who, LEDGE)
	enter(who)
	leap(who, point("step0"), 0.55, 0.5)
	_claim(who, SHELF)
	leap(who, point("step1"), 0.55, 0.5)
	_claim(who, TOP)
	leap(who, point("step2"), 0.6, 0.55)
	who.steps.append({"face": -0.2})
	who.steps.append({"call": func() -> void: who.quack()})
	who.steps.append({"trick": ["wave", "flap", "hop"].pick_random()})
	_claim(who, FALL)
	leap(who, point("start"), 0.5, 0.5)
	who.steps.append({"call": func() -> void:
		sound("slide", -5.0)
		puff(who.position, 14, 70.0, 2.4)})
	var ride_ := {"way": 0.0, "speed": 0.9, "from": Vector3.ZERO, "long": randf_range(4.0, 6.0), "slot": 0, "float": randf() < 0.45}
	who.steps.append({"act": func(time: float, delta: float) -> bool: return _slide(who, ride_, time, delta)})
	who.steps.append({"call": func() -> void:
		ride_.slot = POOL_B if _taken(POOL_A, who) else POOL_A
		_at[who.get_instance_id()] = ride_.slot
		ride_.from = who.position
		_bright = maxf(_bright, 0.6)
		sound("splash", -3.0)
		puff(who.position + Vector3(0, 0.1, 0.2), 46, 42.0, 5.2)})
	who.steps.append({"act": func(time: float, delta: float) -> bool: return _swim_round(who, ride_, time, delta)})
	who.steps.append({"call": func() -> void:
		who.stance = "stand"
		who.lean = Vector2.ZERO
		_at.erase(who.get_instance_id())
		sound("splash", -14.0, 1.4)
		puff(who.position + Vector3(0, 0.2, 0), 16)
		var right := who.position.x > position.x - 0.45
		leave(who, 2.0 if right else -2.75, 2.15 + randf_range(-0.2, 0.4), "shake")
		who.steps.insert(who.steps.size() - 1, {"call": func() -> void:
			sound("shake", -8.0)
			puff(who.position + Vector3(0, 0.7, 0), 30, 180.0, 2.8)})})


func _slide(who: Resident, ride_: Dictionary, time: float, delta: float) -> bool:
	if time <= delta * 1.5:
		who.stance = "belly"
		ride_.way = _path.get_closest_offset(who.position)
	ride_.speed += 4.2 * delta
	ride_.way = minf(float(ride_.way) + float(ride_.speed) * delta, _path.get_baked_length())
	var here := _path.sample_baked(ride_.way)
	var ahead := _path.sample_baked(minf(float(ride_.way) + 0.35, _path.get_baked_length()))
	who.position = who.position.lerp(here, 1.0 - exp(-20.0 * delta))
	who.rotation.y = lerp_angle(who.rotation.y, 0.0, 1.0 - exp(-14.0 * delta))
	var down := ahead - here
	if down.length() > 0.05:
		who.lean.x = lerpf(who.lean.x, atan2(-down.y, down.z), 1.0 - exp(-10.0 * delta))
	who.eyes = "happy"
	who.wings = 0.75
	if int(time * 9.0) != int((time - delta) * 9.0):
		puff(who.position + Vector3(0, 0.1, 0), 4, 60.0, 2.2, Color("#f4fdff"), 0.06, 0.5)
	return float(ride_.way) >= _path.get_baked_length() - 0.02


func _swim_round(who: Resident, ride_: Dictionary, time: float, delta: float) -> bool:
	var a := _lap + (PI if ride_.slot == POOL_B else 0.0)
	var goal := point("pool") + Vector3(cos(a) * SWIM.x, -0.17, sin(a) * SWIM.y + 0.12)
	var t := clampf(time / 1.1, 0.0, 1.0)
	var from: Vector3 = ride_.from
	# under the water first, then up like a cork
	who.position = from.lerp(goal, smoothstep(0.0, 1.0, t)) - Vector3(0, 0.55 * sin(minf(1.0, t * 1.4) * PI), 0) * (1.0 if t < 0.72 else 0.0)
	var lazy: bool = ride_.float and time > float(ride_.long) * 0.45
	who.stance = "float" if lazy else "swim"
	who.lean = Vector2.ZERO
	who.eyes = "happy"
	who.wings = 0.0
	who.rotation.y = lerp_angle(who.rotation.y, atan2(-sin(a) * SWIM.x, cos(a) * SWIM.y) + (PI if lazy else 0.0), 1.0 - exp(-6.0 * delta))
	if not lazy and int(time * 2.0) != int((time - delta) * 2.0):
		puff(who.position + Vector3(0, 0.12, 0), 5, 60.0, 1.8, Color("#f4fdff"), 0.045, 0.5)
	return time > float(ride_.long)
