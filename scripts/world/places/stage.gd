extends Place
## A concert: one sings, one drums, one dances, the others jump in front of the stage. Lights sweep, notes fly, confetti at the end.

const LONG := 12.0
## One beat of the music (band.ogg), in seconds.
const BEAT := 0.62
const COLORS: Array[Color] = [Color("#ff4f64"), Color("#33e0b0"), Color("#4aa8ff"), Color("#ffd23c"), Color("#d06bff")]
## Who stands where: the first three on the stage, then the audience (x, z).
const PARTS: Array[String] = ["song", "drums", "dance"]
const CROWD: Array[Vector2] = [Vector2(-1.7, 2.75), Vector2(0.75, 2.75), Vector2(-0.5, 3.3), Vector2(2.1, 2.3)]

var _show := 0.0
var _flash := 0.0
var _shine := 0.0
var _swing := 0.0
var _next_note := 0.0
var _beats := 0
var _cast: Array[Resident] = [null, null, null, null, null, null, null]
var _spots: Array[Node3D] = []
var _looks: Array[StandardMaterial3D] = []
var _glass: Array[StandardMaterial3D] = []
var _band: AudioStreamPlayer
var _note: Mesh
var _sticks: Array[Node3D] = []


func _build() -> void:
	seats = 7
	guests = 6
	rest = 24.0
	tall = 4.3
	_band = loop("band", -9.0)
	var all: Node3D = (load("res://assets/models/toys.glb") as PackedScene).instantiate()
	_note = (all.find_child("Note", true, false) as MeshInstance3D).mesh
	all.free()
	for i in 5:
		_spots.append(node("Spot%d" % (i + 1)))
		_make_light(_spots[i], COLORS[i])


## A bright glass and a cone of light under a spotlight.
func _make_light(under: Node3D, color: Color) -> void:
	var glass := StandardMaterial3D.new()
	glass.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glass.albedo_color = color
	_glass.append(glass)
	var ball := SphereMesh.new()
	ball.radius = 0.145
	ball.height = 0.16
	ball.radial_segments = 14
	ball.rings = 6
	ball.material = glass
	var lens := MeshInstance3D.new()
	lens.mesh = ball
	lens.position.y = -0.19
	lens.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	under.add_child(lens)
	var look := StandardMaterial3D.new()
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	var fade := Gradient.new()  # bright at the lamp, nothing at the end
	fade.set_color(0, Color.WHITE)
	fade.set_color(1, Color(1, 1, 1, 0))
	var picture := GradientTexture2D.new()
	picture.gradient = fade
	picture.width = 4
	picture.fill_to = Vector2(0, 0.5)  # the sides of a cylinder use the upper half of the texture
	look.albedo_texture = picture
	_looks.append(look)
	var cone := CylinderMesh.new()
	cone.top_radius = 0.13
	cone.bottom_radius = 0.62
	cone.height = 3.0
	cone.radial_segments = 14
	cone.rings = 1
	cone.cap_top = false
	cone.cap_bottom = false
	cone.material = look
	var beam := MeshInstance3D.new()
	beam.mesh = cone
	beam.position.y = -1.72
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	under.add_child(beam)


func _process(delta: float) -> void:
	super(delta)
	if _show > 0.0:
		_show -= delta
		if _show <= 0.0:
			_finale()
	var on := _show > 0.0 and seen and enclosure.care.who == null and not enclosure.egg.active
	if on != _band.playing:
		if on:
			_band.play()
		else:
			_band.stop()
	if not _sticks.is_empty() and not _plays(1):
		_drop_sticks()


## Whether somebody is in this part now.
func _plays(part_: int) -> bool:
	return is_instance_valid(_cast[part_]) and _cast[part_].toy == id


func _live(delta: float) -> void:
	_flash = move_toward(_flash, 0.0, delta * 0.5)
	var party := 1.0 if _show > 0.0 else 0.0
	_shine = move_toward(_shine, maxf(party, minf(1.0, _flash * 2.0)), delta * 3.0)
	_swing += delta * (0.35 + 1.5 * _shine)
	var beat := fposmod(_time, BEAT) / BEAT
	var kick := pow(1.0 - beat, 3.0) * _shine
	for i in 5:
		var aim := spot(-0.55 + (i - 2) * -0.45 + sin(_swing * (0.8 + 0.13 * i) + i * 1.9) * 1.2, -0.5 + cos(_swing * (0.6 + 0.11 * i) + i * 2.6) * 0.9, 0.4)
		var up := -_spots[i].global_position.direction_to(aim)
		var side := up.cross(Vector3.BACK).normalized()
		_spots[i].global_basis = Basis(side, up, side.cross(up))
		var color := COLORS[i]
		if _shine > 0.01:  # the colours walk from lamp to lamp
			var walk_ := _time * 0.8 + i
			color = COLORS[int(walk_) % 5].lerp(COLORS[int(walk_ + 1.0) % 5], smoothstep(0.7, 1.0, fposmod(walk_, 1.0)))
		_glass[i].albedo_color = color.lerp(Color.WHITE, 0.25 + 0.35 * kick)
		color.a = 0.14 + 0.14 * _shine + 0.12 * kick
		_looks[i].albedo_color = color
	for side: String in ["L", "R"]:
		node("Membrane" + side).scale = Vector3(1.0 + 0.05 * kick, 1.0 + 0.02 * kick, 1.0 + 0.7 * kick)
	node("Kick").scale = Vector3.ONE * (1.0 + (0.07 * kick if _plays(1) else 0.0))
	var hit_ := kick if _plays(1) else _flash
	node("CymbalL").rotation = Vector3(0.05 + 0.3 * hit_ * sin(_time * 21.0), 0, 0.10)
	node("CymbalR").rotation = Vector3(0.05, 0, -0.10 + 0.3 * hit_ * sin(_time * 23.0))
	if _show > 0.0:
		_next_note -= delta
		if _next_note <= 0.0:
			_next_note = BEAT / 2.0
			_beats += 1
			_make_note([spot(-3.2, 0.9, 1.0), spot(2.2, 0.9, 1.0), spot(0.4, 0.4, 1.5)][_beats % 3])


## See Toys._make_note().
func _make_note(from: Vector3) -> void:
	var note := MeshInstance3D.new()
	note.mesh = _note
	var look := StandardMaterial3D.new()
	look.albedo_color = COLORS.pick_random()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	note.material_override = look
	note.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	enclosure.add_child(note)
	var away := Vector3(randf_range(-0.9, 0.9), randf_range(1.6, 2.6), randf_range(0.3, 1.0))
	var rise := note.create_tween()
	rise.tween_method(func(t: float) -> void:
		note.position = from + away * t + Vector3(sin(t * 9.0) * 0.2, 0, 0)
		note.rotation.z = sin(t * 11.0) * 0.4
		note.scale = Vector3.ONE * 2.6 * minf(1.0, minf(t * 6.0, (1.0 - t) * 4.0) + 0.02), 0.0, 1.0, 2.2)
	rise.tween_callback(note.queue_free)


func _confetti(amount: int) -> void:
	for color in COLORS:
		for x: float in [-3.2, 2.2]:
			puff(spot(x, 0.7, 1.7), amount, 32.0, 7.0, color, 0.06, 1.8, Vector3(-signf(x) * 0.35, 1, 0.25), -5.0)


func _tapped() -> void:
	_flash = 1.0
	sound("bell", -10.0, 1.6)
	_confetti(5)


func _finale() -> void:
	_flash = 1.0
	sound("cheer", -7.0)
	sound("confetti", -6.0)
	_confetti(16)


func _begin() -> void:
	if _show <= 0.0:
		_show = LONG
		_next_note = 0.0
	else:
		_show = maxf(_show, 5.0)  # late, but it still has its moment


func _give_sticks(who: Resident) -> void:
	_drop_sticks()
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("#e8bd84")
	for side: String in ["WingL", "WingR"]:
		var wing := who.part(side) as MeshInstance3D
		var shape := CylinderMesh.new()
		shape.top_radius = 0.022
		shape.bottom_radius = 0.028
		shape.height = 0.46
		shape.radial_segments = 6
		shape.rings = 0
		shape.material = wood
		var stick := MeshInstance3D.new()
		stick.mesh = shape
		stick.rotation.x = PI / 2.0 + 0.25
		if wing and wing.mesh:
			stick.position = Vector3(0, wing.mesh.get_aabb().position.y + 0.06, 0.20)
		who.part(side).add_child(stick)
		_sticks.append(stick)


func _drop_sticks() -> void:
	for stick: Variant in _sticks:
		if is_instance_valid(stick):
			(stick as Node3D).queue_free()
	_sticks.clear()


func _play(who: Resident, hurry: bool) -> void:
	var part_ := 0
	while part_ < 6 and _plays(part_) and _cast[part_] != who:
		part_ += 1
	_cast[part_] = who
	if part_ < 3:
		_perform(who, part_, hurry)
	else:
		_watch(who, CROWD[part_ - 3], hurry)


func _perform(who: Resident, part_: int, hurry: bool) -> void:
	var at := point(PARTS[part_])
	var front := map.free_near(spot([0.9, -0.6, -1.5][part_], 1.9))
	walk(who, front.x - position.x, front.z - position.z, 1.8 if hurry else 1.2)
	enter(who)
	leap(who, at, 1.3, 0.8)
	who.steps.append({"face": 0.0})
	who.steps.append({"call": func() -> void:
		_begin()
		if part_ == 1:
			_give_sticks(who)})
	match part_:
		0: who.steps.append({"act": _sing.bind(who)})
		1: who.steps.append({"act": _drum.bind(who)})
		2: who.steps.append({"act": _dance.bind(who)})
	who.steps.append({"call": func() -> void:
		if part_ == 1:
			_drop_sticks()
		who.watch = Vector2.INF
		who.lean = Vector2.ZERO
		who.position = at
		who.quack()})
	who.steps.append({"trick": ["wave", "flap", "signature"][part_]})
	leave(who, front.x - position.x, front.z - position.z, "hop")


func _sing(_time_: float, _delta: float, who: Resident) -> bool:
	var beat := _time / BEAT
	who.eyes = "happy"
	who.beak = clampf(0.25 + sin(beat * TAU) * 0.5 + sin(beat * PI * 0.5) * 0.6, 0.0, 1.0)
	who.lean = Vector2(0.06 * sin(beat * PI), 0.13 * sin(beat * PI))
	# the long note: wings wide open
	who.wings = lerpf(who.wings, 0.75 if fposmod(beat, 8.0) > 5.0 else 0.15 + 0.1 * sin(beat * TAU), 0.15)
	return _show <= 0.0


func _drum(time: float, _delta: float, who: Resident) -> bool:
	var beat := _time / BEAT
	who.eyes = "happy"
	who.wings = 0.10 + 0.34 * absf(sin(beat * TAU))
	who.lean = Vector2(0.10 + 0.10 * cos(beat * TAU * 2.0), 0.16 * sin(beat * TAU))
	who.beak = 0.7 if fposmod(beat, 4.0) > 3.4 else 0.0
	if fposmod(time, BEAT * 8.0) < _delta and time > 1.0:
		sound("bell", -20.0, 2.0)
	return _show <= 0.0


func _dance(_time_: float, _delta: float, who: Resident) -> bool:
	if not who.busy and _show > 1.2:
		who.trick(["dance", "spin", "dance", "flap", "wobble", "hop"].pick_random())
	who.eyes = "happy"
	return _show <= 0.0


## In front of the stage: jumps, waves, and now and then looks round at the player: did you see that?
func _watch(who: Resident, at: Vector2, hurry: bool) -> void:
	walk(who, at.x, at.y, 1.8 if hurry else 1.2)
	var state := {"next": 0.0, "yaw": PI}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if state.next <= time and not who.busy:
			var to := point("middle") - who.position
			state.yaw = atan2(to.x, to.z) if randf() < 0.75 else randf_range(-0.4, 0.4)
			state.next = time + randf_range(0.5, 1.0)
			if _show > 0.0:
				who.trick(["hop", "hop", "flap", "dance", "wave"].pick_random())
		who.rotation.y = lerp_angle(who.rotation.y, state.yaw, 1.0 - exp(-8.0 * delta))
		who.eyes = "happy"
		return _show <= 0.0 and not (_plays(0) and _cast[0].steps.size() > 4) and not (_plays(1) and _cast[1].steps.size() > 4) and time > 1.0})
	who.steps.append({"trick": "flap"})
	leave(who, at.x, at.y, ["hop", "wave", "spin"].pick_random())
