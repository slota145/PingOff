extends VillainMachine
## Doctor Mors in his walking robot: legs like a clock, boxing gloves on springs, a dome of glass.

var _springs: Array[MeshInstance3D] = []
var _knees := 0.0


func build() -> void:
	_take("machine_mors", {"LegL": "Hips", "LegR": "Hips", "BootL": "LegL", "BootR": "LegR", "Body": "Hips", "Grill": "Body", "Dome": "Body", "Aerial": "Body",
		"ArmL": "Body", "ArmR": "Body", "ForeL": "ArmL", "ForeR": "ArmR", "GloveL": "ForeL", "GloveR": "ForeR"})
	_pieces = {"glove_l": [_parts.GloveL], "glove_r": [_parts.GloveR], "grill": [_parts.Grill], "dome": [_parts.Dome]}
	_seat("foe_mors", _parts.Body, Vector3(0, 5.2, 0.5), 1.45)
	for k in 2:
		var spring := MeshInstance3D.new()
		spring.mesh = CityKit.mesh("foe_spring")
		_shine(spring)
		spring.top_level = true
		spring.hide()
		add_child(spring)
		_springs.append(spring)


func _move(delta: float) -> void:
	if _parts.is_empty():
		return
	var phase := who.walked / 5.2 * PI
	var goes := clampf(who.fast / 4.0, 0.0, 1.0) if who.state == "walk" else 0.0
	_knees = lerpf(_knees, goes, 1.0 - exp(-6.0 * delta))
	var high := 0.0
	var squat := 0.0
	match who.state:
		"come":
			high = 110.0 * maxf(0.0, 1.0 - who.time / 1.5)
			squat = 0.95 * exp(-3.5 * maxf(0.0, who.time - 1.5)) if who.time > 1.5 else 0.3
		"aim":
			if who.prank == "stomp":
				squat = smoothstep(0.3, 1.0, who.time) * 0.9
		"do":
			if who.prank == "stomp":
				high = 11.0 * sin(PI * clampf(who.time / 0.9, 0.0, 1.0))
		"open":
			squat = (0.95 * exp(-4.0 * who.time) if who.prank == "stomp" else 0.0) + 0.25
	var reach := 0.0
	var turns: Array[Vector2] = []
	for k in 2:
		var s := 1.0 if k == 0 else -1.0
		var swing := sin(phase) * s * 0.55 * _knees
		var lift := maxf(0.0, cos(phase) * s) * 0.9 * _knees
		var hip := -swing - lift * 0.6 - squat * 0.75
		var knee := lift + squat * 1.35
		turns.append(Vector2(hip, knee))
		reach = maxf(reach, 3.0 * cos(hip) + 4.0 * cos(hip + knee))
	for k in 2:
		_parts[["LegL", "LegR"][k]].rotation.x = turns[k].x
		_parts[["BootL", "BootR"][k]].rotation.x = turns[k].y
	position.y += high
	var roll := 0.05 * sin(phase) * _knees
	if who.state == "open":
		roll += 0.10 * sin(_time * 3.4)
	_parts.Hips.position = _rest.Hips + Vector3(0, reach - 7.0, 0)
	_parts.Body.rotation = Vector3(0.06 * _knees + 0.14 * squat, 0.10 * sin(phase) * _knees, roll + 0.05 * sin(_time * 55.0) * _pain)
	_parts.Aerial.rotation = Vector3(0.1 * sin(_time * 5.0), 0, 0.16 * sin(_time * 6.3))
	for k in 2:
		_arm(k, phase)


func _arm(k: int, phase: float) -> void:
	var side := "L" if k == 0 else "R"
	var s := -1.0 if k == 0 else 1.0
	var arm := _parts["Arm" + side]
	var fore := _parts["Fore" + side]
	var hits := who.prank == "punch" and who.arm == k and who.state in ["aim", "do", "open"]
	var up := 0.0
	if hits:
		match who.state:
			"aim": up = 0.9 * smoothstep(0.2, 0.9, who.time)
			"do": up = lerpf(0.9, -1.25, clampf(who.time / 0.12, 0.0, 1.0))
			"open": up = lerpf(-1.25, 0.0, smoothstep(HeroVillains.TIRED - 0.5, HeroVillains.TIRED, who.time))
	elif who.state == "come" and who.time < 1.5 or who.state == "do":
		up = -2.4
	elif who.state == "beaten":
		up = -2.2 + 0.5 * sin(_time * 19.0 + k)
	arm.rotation = Vector3(lerpf(arm.rotation.x, up + 0.45 * sin(phase) * s * _knees + 0.05 * sin(_time * 1.9 + k), 0.5), 0, s * (0.06 + 0.05 * sin(_time * 2.1)))
	fore.rotation.x = -0.25 - 0.2 * absf(sin(phase)) * _knees
	_springs[k].visible = false
	if not _pieces.has("glove_" + side.to_lower()):
		return
	var glove := _parts["Glove" + side]
	if hits and who.state != "aim":
		var from := fore.global_transform * Vector3(0, -2.6, 0.05)
		var to: Vector3 = who.part("glove_" + side.to_lower()).at
		var way := to - from
		if way.length() > 1.0:
			var down := way.normalized()
			var right := down.cross(Vector3.UP).normalized() if absf(down.y) < 0.97 else Vector3.RIGHT
			glove.global_transform = Transform3D(Basis(right, -down, right.cross(-down)), to - down * 1.4)
			_springs[k].visible = true
			_springs[k].global_transform = Transform3D(Basis(right, right.cross(-down), down * way.length()), from)
	else:
		glove.transform = Transform3D(Basis.IDENTITY, _rest["Glove" + side])


func lose(part: String) -> void:
	for spring in _springs:
		spring.hide()
	super(part)
