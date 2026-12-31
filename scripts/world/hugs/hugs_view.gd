class_name HugsView
extends Node3D
## Draws what happens in hugs_round.gd: the penguin and its friend, the crowd, everything that flies, lies and glows.

const SHADOW := 0.028
const PICKED := {"coin": 1.5, "heart": 1.0, "magnet": 0.9, "hourglass": 0.9, "dinner": 1.0}
const POP := {"plain": "#ffffff", "ice": "#a5e4ff", "flowers": "#ff9dc4", "wings": "#ffc4ea", "box": "#e2b27a"}
const THROWN_FOR := 0.26
const GLOWS := {"flake_blue": Color(0.05, 0.42, 1.0, 0.62), "flake_green": Color(0.0, 0.62, 0.20, 0.66), "flake_purple": Color(0.50, 0.08, 0.95, 0.70), "flake_gold": Color(1.0, 0.50, 0.0, 0.80)}
const WIDE := {"flake_blue": 0.55, "flake_green": 0.68, "flake_purple": 0.82, "flake_gold": 1.05}
const RAINBOW: Array[String] = ["#ff6b6b", "#ffb03a", "#ffe14d", "#6fdc6f", "#4db8ff", "#c77dff"]

var play: HugsRound
var many: HugsMany
var bits := HugsBits.new()
var runner: Penguin
var pal: Penguin
var giant: HugsGiant
var time := 0.0
var _giants: Dictionary[String, HugsGiant] = {}
var _giant_foe: HugsFoe
var _old: Array[Dictionary] = []
var _warm: Node3D
var _cloud: Node3D
var _hedgehog: Node3D
var _drones: Array[Node3D] = []
var _accordion: Node3D
var _bellows: Node3D
var _waves: Array[MeshInstance3D] = []
var _marks: Array[MeshInstance3D] = []
var _goods: Dictionary[String, Array] = {}
var _used: Dictionary[String, int] = {}
var _look := "snow"
var _pal_look := "snow"
var _style := "ball"
var _pal_style := "ball"
var _aim := Vector2.ZERO
var _aimed := 0.0
var _kick := 0.0
## Popped snowmen on their way up into the air, and the stars of hits.
var _fliers: Array[Dictionary] = []
var _pows: Array[Dictionary] = []
var _walked_from := Vector2.ZERO


func build(round_: HugsRound) -> void:
	play = round_
	many = HugsMany.new()
	add_child(many)
	many.know("spot")
	for kind in HugsBook.FOES:
		many.know("snowman_" + kind)
	for id: String in ["bit", "bubble", "flake_blue", "flake_green", "flake_purple", "flake_gold", "snowball", "boomerang", "spike", "rocket", "fish", "bolt", "cocoa", "note", "cookie", "heap", "heart", "glow", "pow", "rim_flake_blue", "rim_flake_green", "rim_flake_purple", "rim_flake_gold"]:
		many.know(id)
	dress(play.species, play.friend)
	_warm = _model("fire")
	_cloud = _model("cloud")
	_hedgehog = _model("hedgehog")
	_accordion = _model("accordion")
	_bellows = _accordion.find_child("Bellows*", true, false)
	for i in 3:
		_drones.append(_model("drone"))
	for i in 3:
		var ring := MeshInstance3D.new()
		ring.mesh = BattleMeshes.disc(0.72, 0.12, 48)
		ring.material_override = BattleMeshes.film(Color.WHITE)
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ring.hide()
		add_child(ring)
		_waves.append(ring)
	for i in 8:
		var mark := MeshInstance3D.new()
		var sheet := PlaneMesh.new()
		sheet.size = Vector2(2, 2)
		mark.mesh = sheet
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/battle_mark.gdshader")
		mark.material_override = look
		mark.custom_aabb = AABB(Vector3(-5, -1, -5), Vector3(10, 2, 10))
		mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mark.hide()
		add_child(mark)
		_marks.append(mark)
	for id: String in ["pot", "barrel", "carrot", "lamp", "chest", "chest_gold", "gift", "magnet", "heart", "hourglass", "dinner", "coin"]:
		_goods[id] = []
		for i in (4 if id in HugsRound.BREAK else 12 if id == "coin" else 6 if id == "heart" else 2):
			_goods[id].append(_model(id))
	var ids := HugsBook.GIANTS.values()  # the first one is ready before the round
	ready_giant(ids[(ids.find(HugsBook.GIANTS[play.land]) + play.giants) % ids.size()])
	play.popped.connect(_on_popped)
	play.struck.connect(func(foe: HugsFoe, strong: bool) -> void:
		bits.burst(_at(foe.at, foe.high + 0.7), 8 if strong else 4, Color("#eaf6ff"), 4.4, 0.17, 0.42)
		_pow(foe.at, foe.high + 0.75, 0.62 if strong else 0.46, Color("#ffffff"))
		if foe.giant != "" and giant and Engine.get_process_frames() % 12 == 0:
			giant.play("hit"))
	play.hugged.connect(func(_foe: HugsFoe) -> void:
		for i in 7:
			_old.append({"id": "heart", "at": _at(play.at, 0.9), "way": Vector3(sin(i * TAU / 7.0) * 1.6, 2.2, cos(i * TAU / 7.0) * 1.6), "time": 0.0, "last": 1.1, "size": 0.45})
		runner.trick("wobble"))
	play.landed.connect(_on_landed)
	play.broke.connect(func(_what: String, where: Vector2) -> void: bits.burst(_at(where, 0.4), 14, Color("#d9a066"), 4.0, 0.15))
	play.found.connect(func(what: String, where: Vector2, count: int) -> void:
		bits.burst(_at(where, 0.5), 8 + mini(count, 40), Color("#ffd94d") if what in ["coin", "chest", "chest_gold", "gift"] else Color("#ff9db5"), 4.5, 0.14, 0.7)
		if what.begins_with("chest"):  # it stays open for a moment
			_old.append({"id": what, "at": _at(where), "way": Vector3.ZERO, "time": 0.0, "last": 1.6, "size": 1.0, "open": true}))
	play.giant_acts.connect(func(_foe: HugsFoe, what: String) -> void:
		if giant:
			giant.play(what))
	play.giant_gone.connect(func(_foe: HugsFoe) -> void:
		if giant:
			giant.play("bye")
		_giant_foe = null)
	play.giant_came.connect(func(foe: HugsFoe) -> void:
		ready_giant(foe.giant)
		giant = _giants[foe.giant]
		giant.show()
		giant.play("")
		_giant_foe = foe)


func dress(species: String, friend: String) -> void:
	if is_instance_valid(runner):
		runner.queue_free()
	runner = Slide._penguin(species)
	add_child(runner)
	if is_instance_valid(pal):
		pal.queue_free()
	pal = null
	if friend != "":
		pal = Slide._penguin(friend)
		pal.light = true
		add_child(pal)
	_look = look_of(species)
	_style = Catalog.THROWS.get(species, "ball")
	_pal_style = Catalog.THROWS.get(friend, "ball")
	_pal_look = look_of(friend) if friend != "" else "snow"
	many.know("throw:" + _look)
	many.know("throw:" + _pal_look)


## What this penguin throws in the snowball battle.
static func look_of(species: String) -> String:
	BattleMeshes.learn(species)
	for block: Dictionary in BattleStyles.throw_of(species).get("throw", []):
		if block.has("shot") and block.shot.has("look"):
			return block.shot.look
	return "snow"


func ready_giant(id: String) -> void:
	if _giants.has(id):
		return
	var one := HugsGiant.new()
	add_child(one)
	one.build(id)
	one.hide()
	_giants[id] = one


func _model(id: String) -> Node3D:
	var node: Node3D
	if id == "coin":
		node = FlockKit.model("coin", false)
		for part: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):  # there is no sky to shine in: gold without it is grey
			for i in part.mesh.get_surface_count():
				var look := part.get_active_material(i) as BaseMaterial3D
				if look:
					look = look.duplicate()
					look.metallic = 0.0
					look.albedo_color = look.albedo_color.lightened(0.12)
					part.set_surface_override_material(i, look)
	else:
		node = (load(HugsMany.FILE % id) as PackedScene).instantiate()
		KartWorld.painted(node)
	for part: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.hide()
	add_child(node)
	return node


static func _at(where: Vector2, high := 0.0) -> Vector3:
	return Vector3(where.x, high, where.y)


## +z of a model turned along a way.
static func _to(way: Vector2) -> Basis:
	return Basis(Vector3.UP, atan2(way.x, way.y))


func frame(delta: float, moving: bool) -> void:
	time += delta
	many.position = Vector3(play.at.x, 0, play.at.y)
	many.begin()
	_penguins(delta, moving)
	_crowd()
	_shots()
	_lying(delta)
	_blows(delta)
	_powers(delta)
	_things(delta)
	_giant(delta, moving)
	bits.frame(delta, many)
	_leave(delta)
	many.finish()


func _spot(where: Vector2, wide: float) -> void:
	many.put("spot", Vector3(where.x, SHADOW, where.y), Basis.from_scale(Vector3(wide, 1, wide)))


func _penguins(delta: float, moving: bool) -> void:
	var gone := play.at.distance_to(_walked_from)
	_walked_from = play.at
	if gone < 1.0:
		runner.walked += gone
	runner.waddle = lerpf(runner.waddle, play.speed if moving else 0.0, 1.0 - exp(-10.0 * delta))
	runner.position = _at(play.at)
	_aimed = maxf(0.0, _aimed - delta)
	var look := _aim if _aimed > 0.0 and not play.calm else play.facing  # it turns to the one it throws at
	runner.rotation.y = lerp_angle(runner.rotation.y, atan2(look.x, look.y), 1.0 - exp(-(24.0 if _aimed > 0.0 else 14.0) * delta))
	_kick = maxf(0.0, _kick - delta * 5.5)
	var squash := 0.16 * _kick * sin(_kick * 7.0)
	runner.scale = Vector3(1.0 - squash * 0.6, 1.0 + squash, 1.0 - squash * 0.6)
	runner.visible = play.safe <= 0.0 or play.over or play.safe > HugsRound.SAFE - 0.35 or play.calm or fmod(play.safe, 0.22) > 0.08
	runner.eyes = "happy" if play.over or play.calm else "open"
	runner.wings = 0.8 if play.calm else 0.0
	_spot(play.at, 0.62)
	if pal:
		var before := Vector2(pal.position.x, pal.position.z)
		pal.walked += before.distance_to(play.friend_at) if before.distance_to(play.friend_at) < 1.0 else 0.0
		pal.waddle = clampf(before.distance_to(play.friend_at) / maxf(delta, 0.001) / 3.0, 0.0, 1.0)
		pal.position = _at(play.friend_at)
		pal.rotation.y = lerp_angle(pal.rotation.y, atan2(play.friend_way.x, play.friend_way.y), 1.0 - exp(-9.0 * delta))
		_spot(play.friend_at, 0.6)


func _crowd() -> void:
	var frozen := play.frozen > 0.0
	for foe in play.foes:
		if foe.giant != "" or foe.gone:
			continue
		var off := foe.at - play.at
		if absf(off.x) > 17.0 or off.y > 9.5 or off.y < -15.0:
			continue
		var turned := _to(Vector2.from_angle(foe.turn))
		var white := foe.white * 0.9
		if frozen:
			white = -1.0
		elif foe.slow > 0.0 and white <= 0.0:
			white = -0.4
		if foe.held > 0.0 and foe.bubble <= 0.0:
			turned = turned * Basis(Vector3.BACK, 0.22 * sin(foe.phase))
		if foe.bubble > 0.0:
			turned = turned * Basis(Vector3.BACK, 0.18 * sin(foe.phase))
			many.put("bubble", _at(foe.at, foe.high + 0.65), Basis.from_scale(Vector3.ONE * (0.72 + foe.r * 0.5) * (1.0 + 0.03 * sin(foe.phase * 1.7))))
		if foe.white > 0.0:  # flat from the blow, then long, then itself again
			var blow := foe.white * sin(foe.white * 5.5 - 2.4)
			turned = turned.scaled(Vector3(1.0 + 0.34 * blow, 1.0 - 0.36 * blow, 1.0 + 0.34 * blow))
		many.put("snowman_" + foe.kind, _at(foe.at, foe.high), turned, Color(foe.phase, 0.0 if frozen or not foe.awake else 1.0, foe.hug, white))
		_spot(foe.at, foe.r * 1.45)


func _on_popped(foe: HugsFoe) -> void:
	var color := Color(POP.get(foe.kind, "#ffffff"))
	bits.burst(_at(foe.at, 0.55 + foe.high), 7 if foe.r < 0.35 else 18 if foe.r > 0.6 else 11, color, 4.2, 0.24 if foe.r < 0.6 else 0.36, 0.5)
	var off := (foe.at - play.at).normalized()
	_pow(foe.at, 0.7 + foe.high, 0.55 + foe.r * 0.9, color.lerp(Color("#fff2a0"), 0.55))
	if _fliers.size() < 46:
		var way := (foe.push.normalized() if foe.push.length() > 1.0 else off) * randf_range(3.6, 5.6)
		_fliers.append({"id": "snowman_" + foe.kind, "at": _at(foe.at, foe.high), "way": Vector3(way.x, randf_range(6.0, 8.0), way.y), "turn": foe.turn, "time": 0.0, "last": 0.44, "size": 1.0, "color": color, "phase": foe.phase})
	if _old.size() < 30:
		_old.append({"id": "heap", "at": _at(foe.at), "way": Vector3.ZERO, "time": 0.0, "last": 0.8, "size": foe.r * 1.3})


func _on_landed(what: String, where: Vector2, size: float) -> void:
	match what:
		"fish":
			bits.burst(_at(where, 0.15), 16, Color("#59c8f2"), 4.5 + size, 0.2, 0.55, 12.0, 1.6)
		"bolt":
			bits.burst(_at(where, 0.3), 8, Color("#ffe14d"), 4.5, 0.13, 0.35, 4.0)
		"rocket":
			for i in 3:
				bits.burst(_at(where, 0.6), 7, Color(RAINBOW[randi() % RAINBOW.size()]), 5.5, 0.17, 0.6, 5.0)
		"lob":
			bits.burst(_at(where, 0.25), 16, Color("#eaf6ff"), 5.0, 0.22)
			_pow(where, 0.35, size * 0.8, Color.WHITE)
		"mighty":
			bits.burst(_at(where, 0.5), 18, Color("#ffd94d"), 7.0, 0.2, 0.55)
			bits.burst(_at(where, 0.4), 12, Color("#eaf6ff"), 5.0, 0.28, 0.5)
			_pow(where, 0.8, size * 1.15, Color("#ffd53d"))
			_pow(where, 0.86, size * 0.7, Color.WHITE)
		"bubble":
			bits.burst(_at(where, 1.3), 9, Color("#ffc4ea"), 3.2, 0.11, 0.35, 2.0)
		"mark":
			bits.burst(_at(where, 0.1), 26, Color("#ffffff"), 4.0 + size * 1.6, 0.3, 0.6)
		"box":
			bits.burst(_at(where, 0.5), 8, Color("#d9a066"), 3.5, 0.18)


func _shots() -> void:
	for shot in play.shots:
		if shot.time < 0.0 or shot.gone:
			continue
		var part := shot.time / shot.last
		var big := 1.25 if shot.grand else 1.0
		match shot.kind:
			"own", "lob":
				var look := _pal_look if shot.who == play.friend and play.friend != "" else _look
				var info := BattleMeshes.info(look)
				var high := 0.65 + (sin(part * PI) * 2.4 if shot.kind == "lob" else 0.0)
				if shot.mighty:
					big *= 1.35
				var size: float = 0.46 / float(info[1]) * big
				many.put("throw:" + look, _at(shot.at, high), _turned(info[2], shot).scaled(Vector3.ONE * size))
				_spot(shot.at, 0.36 * big)
				_tail(shot, high, big)
			"back":
				if shot.who != "":
					var look := _pal_look if shot.who == play.friend else _look
					var info := BattleMeshes.info(look)
					many.put("throw:" + look, _at(shot.at, 0.65), _turned(info[2], shot).scaled(Vector3.ONE * 0.42 / float(info[1]) * big))
				else:
					many.put("boomerang", _at(shot.at, 0.65), Basis(Vector3.RIGHT, 0.25) * Basis(Vector3.UP, shot.time * 17.0) * Basis.from_scale(Vector3.ONE * shot.r * 2.1))
					if Engine.get_process_frames() % 2 == 0:
						bits.burst(_at(shot.at, 0.6), 1, Color(RAINBOW[int(shot.time * 14.0) % 6]), 0.4, 0.16, 0.35, 0.0)
				_spot(shot.at, 0.45)
			"ball":
				many.put("snowball", _at(shot.at, lerpf(shot.high, 0.5, minf(1.0, part * 2.0))), Basis.from_scale(Vector3.ONE * 0.5 * big))
			"spike":
				many.put("spike", _at(shot.at, 0.4), _to(shot.way) * Basis.from_scale(Vector3.ONE * 1.1 * big))
			"roll":
				var axis := Vector3(shot.way.y, 0, -shot.way.x)
				many.put("snowball", _at(shot.at, shot.r * 0.95), Basis(axis, shot.time * shot.pace / shot.r) * Basis.from_scale(Vector3.ONE * shot.r * 2.0))
				_spot(shot.at, shot.r * 1.35)
				if Engine.get_process_frames() % 3 == 0:
					bits.burst(_at(shot.at - shot.way * shot.r, 0.1), 2, Color("#ffffff"), 2.0, 0.2, 0.4)
			"rocket":
				var from := _at(shot.from, 0.8)
				var to := _at(shot.goal, 0.3)
				var here := from.lerp(to, part) + Vector3.UP * sin(part * PI) * 4.0
				var next := from.lerp(to, part + 0.04) + Vector3.UP * sin((part + 0.04) * PI) * 4.0
				many.put("rocket", here, Basis.looking_at(here - next, Vector3(0.01, 1, 0)) * Basis.from_scale(Vector3.ONE * big))
				if Engine.get_process_frames() % 2 == 0:
					bits.burst(here, 1, Color("#ffd94d"), 0.6, 0.15, 0.3, 1.0)
			"fish":  # jumps out of the snow, turns over and falls on them
				var p := minf(part, 1.0)
				var way := -1.0 if shot.goal.x > play.at.x else 1.0
				var here := _at(shot.goal, sin(p * PI) * 2.3 - 0.3) + Vector3(way * (0.5 - p) * 1.8, 0, 0)
				many.put("fish", here, Basis(Vector3.UP, -way * PI / 2.0) * Basis(Vector3.RIGHT, lerpf(-1.1, 1.1, p)) * Basis.from_scale(Vector3.ONE * (1.1 + shot.r * 0.45)))
				_spot(shot.goal, shot.r * 0.8)
			"bolt":
				var size := 1.0 + 0.25 * sin(shot.time * 60.0)
				many.put("bolt", _at(shot.goal, 0.0), Basis.from_scale(Vector3(size, 2.0, size) * (1.0 - part * 0.3)))
			"cocoa":
				var size := shot.r * minf(1.0, shot.time * 5.0) * minf(1.0, (shot.last - shot.time) * 3.0)
				many.put("cocoa", _at(shot.at, 0.03), Basis.from_scale(Vector3(size, 1.0, size)))


func _turned(how: String, shot: HugsShot) -> Basis:
	match how:
		"roll", "axle":
			return Basis(Vector3(shot.way.y, 0, -shot.way.x) if shot.way != Vector2.ZERO else Vector3.RIGHT, shot.time * 14.0)
		"fly", "arrow", "front", "gallop", "stand", "hop", "flap":
			return _to(shot.way if shot.way != Vector2.ZERO else shot.goal - shot.from)
		"spin":
			return Basis(Vector3.RIGHT, 0.25) * Basis(Vector3.UP, shot.time * 16.0)
		"face", "square", "glide":
			return Basis(Vector3.RIGHT, -0.7)
		"wheel":
			return Basis(Vector3.RIGHT, -0.75) * Basis(Vector3.BACK, shot.time * 8.0)
	return Basis(Vector3(0.7, 0.3, 0.65).normalized(), shot.time * 9.0)


func _lying(_delta: float) -> void:
	for flake in play.lying:
		var where: Vector2 = flake.at
		if absf(where.x - play.at.x) > 15.0 or absf(where.y - play.at.y) > 12.0:
			continue
		var id := HugsBook.flake(flake.worth)
		var beat := sin(time * 4.0 + where.x * 3.0)
		var high := 0.16 + 0.10 * beat + minf(flake.pull, 0.5)
		var turned := Basis(Vector3.UP, sin(time * 2.4 + where.y) * 0.45) * Basis.from_scale(Vector3.ONE * 1.18)
		many.put(id, _at(where, high), turned)
		many.put("rim_" + id, _at(where, high), turned)
		var glow: Color = GLOWS[id]
		if play.land in ["fair", "moon"]:  # a dark ground: a bright light under it
			glow = Color(glow.lerp(Color("#d6f6ff"), 0.72), 0.85)
		var wide: float = WIDE[id] * (1.0 + 0.10 * beat)
		many.put("glow", Vector3(where.x, SHADOW + 0.012, where.y), Basis.from_scale(Vector3(wide, 1, wide)), glow)
		if id != "flake_blue" and randf() < 0.03:
			bits.burst(_at(where, 0.6), 1, glow.lightened(0.55), 1.2, 0.12, 0.6, -1.5)


## A quick tail behind a snowball: it shows where the blow comes from.
func _tail(shot: HugsShot, high: float, big: float) -> void:
	if shot.time < 0.03:
		return
	var way := shot.way if shot.kind == "own" else (shot.goal - shot.from).normalized()
	var color := Color("#ffc928") if shot.mighty else Color("#7fd0ff")
	var long := minf(1.0, shot.time * 6.0) * big
	many.put("bit", _at(shot.at - way * 0.50 * long, high), _to(way) * Basis.from_scale(Vector3(0.24 * big, 0.24 * big, 1.05 * long)), color)
	many.put("bit", _at(shot.at - way * 0.85 * long, high), _to(way) * Basis.from_scale(Vector3(0.12 * big, 0.12 * big, 1.15 * long)), color.lightened(0.35))
	if Engine.get_process_frames() % 2 == 0 or shot.mighty:
		bits.burst(_at(shot.at - way * 0.4, high), 1, Color("#ffe27a") if shot.mighty else Color.WHITE, 0.9, 0.15 * big, 0.32, 3.0)


## The star of a hit.
func _pow(where: Vector2, high: float, big: float, color: Color) -> void:
	if _pows.size() < 16:
		_pows.append({"at": _at(where, high) + Vector3(0, 0.35, 0.45), "size": big, "color": color, "time": 0.0, "turn": randf() * TAU})


func _blows(delta: float) -> void:
	var left: Array[Dictionary] = []
	for one in _pows:
		one.time += delta
		var part: float = one.time / 0.17
		if part >= 1.0:
			continue
		var size: float = one.size * (0.55 + 0.75 * sqrt(part)) * (1.0 - pow(part, 5.0))
		many.put("pow", one.at, Basis(Vector3.RIGHT, -0.95) * Basis(Vector3.BACK, one.turn) * Basis.from_scale(Vector3.ONE * size), one.color)
		left.append(one)
	_pows = left
	left = []
	for one in _fliers:
		one.time += delta
		var part: float = one.time / one.last
		if part >= 1.0:
			bits.burst(one.at + Vector3(0, 0.5, 0), 6, one.color, 3.2, 0.17, 0.4)
			continue
		one.way.y -= 17.0 * delta
		one.at += one.way * delta
		var size := 1.0 - 0.75 * part * part
		var axis := Vector3(one.way.z, 0, -one.way.x)
		var spun := Basis(axis.normalized() if axis.length() > 0.1 else Vector3.RIGHT, one.time * 15.0) * _to(Vector2.from_angle(one.turn))
		many.put(one.id, one.at + Vector3(0, 0.45, 0) - spun.y * 0.45 * size, spun.scaled(Vector3.ONE * size), Color(one.phase, 0.0, 1.0, maxf(0.0, 0.9 - part * 1.6)))
		left.append(one)
	_fliers = left


## After a chest: a ring of sparks runs from the penguin.
func joy() -> void:
	runner.trick("flap")
	for i in 36:
		var way := Vector2.from_angle(TAU * i / 36.0)
		bits.burst(_at(play.at + way * 0.6, 0.5), 2, Color(RAINBOW[i % 6]), 7.0, 0.22, 0.7, 5.0)
	_pow(play.at, 0.4, 2.6, Color("#ffe97a"))


func _powers(delta: float) -> void:
	var powers := play.powers if not play.calm else ({} as Dictionary[String, int])
	if powers.has("orbit"):
		for where in play.orbits():
			many.put("snowball", _at(where, 0.6), Basis(Vector3.UP, time * 5.0) * Basis.from_scale(Vector3.ONE * play.size_of("orbit") * 1.9))
			_spot(where, 0.42)
			if Engine.get_process_frames() % 4 == 0:
				bits.burst(_at(where, 0.5), 1, Color("#8fdcff") if not play.super_of("orbit") else Color(RAINBOW[randi() % 6]), 0.4, 0.13, 0.35, 0.0)
	_warm.visible = powers.has("fire")
	if _warm.visible:
		var size := play.size_of("fire")
		_warm.position = _at(play.at, 0.02)
		_warm.rotation.y = time * 0.5
		_warm.scale = Vector3(size, 0.75 + 0.12 * sin(time * 11.0), size)
		if Engine.get_process_frames() % 5 == 0:
			bits.burst(_at(play.at + Vector2.from_angle(randf() * TAU) * size, 0.4), 1, Color("#ffb03a"), 0.8, 0.12, 0.6, -2.0)
	_cloud.visible = powers.has("cloud")
	if _cloud.visible:
		_cloud.position = _cloud.position.lerp(_at(play.at + Vector2(-1.3, -0.9), 2.6 + 0.12 * sin(time * 2.0)), 1.0 - exp(-4.0 * delta))
	_hedgehog.visible = powers.has("hedgehog")
	if _hedgehog.visible:
		_hedgehog.position = _at(play.pet_at, absf(sin(time * 9.0)) * 0.1)
		_hedgehog.basis = _to(play.pet_goal - play.pet_at)
		_spot(play.pet_at, 0.55)
	var drones := play.drones() if powers.has("drone") else ([] as Array[Vector2])
	for i in _drones.size():
		_drones[i].visible = i < drones.size()
		if _drones[i].visible:
			_drones[i].position = _at(drones[i], 1.7 + 0.1 * sin(time * 3.0 + i))
			_drones[i].rotation.y = sin(time + i) * 0.5
			for part: Node3D in _drones[i].find_children("Spin*", "Node3D", true, false):
				part.rotate_object_local(Vector3.UP, delta * 24.0)
	var ring := 0
	for shot in play.shots:
		if shot.kind == "wave" and ring < _waves.size():
			var part := shot.time / shot.last
			var node := _waves[ring]
			ring += 1
			node.show()
			node.position = _at(play.at, 0.12)
			var size := maxf(0.05, shot.r * part)
			node.scale = Vector3(size, 1, size)
			(node.material_override as StandardMaterial3D).albedo_color = Color(Color.from_hsv(fmod(part * 0.9 + 0.8, 1.0), 0.55, 1.0), 0.75 * (1.0 - part * part))
			if part < 0.15:
				for i in 6:
					_old.append({"id": "note", "at": _at(play.at, 0.8), "way": Vector3(cos(i * TAU / 6.0), 0.35, sin(i * TAU / 6.0)) * shot.r * 1.1, "time": 0.0, "last": 0.75, "size": 1.0})
				_accordion.set_meta("squeeze", 1.0)
	for i in range(ring, _waves.size()):
		_waves[i].hide()
	_accordion.visible = powers.has("accordion")
	if _accordion.visible:
		var squeeze: float = maxf(0.0, _accordion.get_meta("squeeze", 0.0) - delta * 1.6)
		_accordion.set_meta("squeeze", squeeze)
		_accordion.position = _at(play.at + Vector2(1.0, -0.5), 1.35 + 0.08 * sin(time * 2.6))
		_accordion.scale = Vector3.ONE * 0.8
		if is_instance_valid(_bellows):
			_bellows.scale.x = 1.0 - 0.35 * sin(squeeze * PI)


func _things(delta: float) -> void:
	_used.clear()
	for thing in play.goods:
		var kind: String = thing.kind
		var k: int = _used.get(kind, 0)
		if not _goods.has(kind) or k >= _goods[kind].size():
			continue
		_used[kind] = k + 1
		var node: Node3D = _goods[kind][k]
		node.show()
		var high := 0.0
		if PICKED.has(kind):
			high = 0.35 + 0.1 * sin(time * 4.0 + k)
			node.rotation.y = time * 2.0
			node.scale = Vector3.ONE * PICKED[kind] * minf(1.0, thing.time * 5.0 + 0.1)
		else:
			var size := minf(1.0, thing.time * 4.0 + 0.05)
			node.scale = Vector3.ONE * size
			if kind == "gift":
				var off: Vector2 = thing.at - play.at
				var fast := off.length() < 5.0
				node.basis = (_to(off) * Basis(Vector3.BACK, (0.16 if fast else 0.04) * sin(thing.time * 14.0))).scaled(Vector3.ONE * size)
				high = absf(sin(thing.time * 10.0)) * (0.35 if fast else 0.0)
			elif kind.begins_with("chest"):
				node.scale *= 1.0 + 0.05 * sin(time * 6.0)
				if Engine.get_process_frames() % 14 == 0:
					bits.burst(_at(thing.at, 0.9), 1, Color("#ffe97a"), 1.4, 0.12, 0.7, 0.0)
		node.position = _at(thing.at, high)
		_spot(thing.at, 0.7 if thing.life > 0.0 else 0.4)
	for kind in _goods:
		for i in range(_used.get(kind, 0), _goods[kind].size()):
			(_goods[kind][i] as Node3D).hide()


func _giant(delta: float, moving: bool) -> void:
	for i in _marks.size():
		var mark := _marks[i]
		mark.visible = i < play.marks.size() and play.marks[i].time >= 0.0
		if mark.visible:
			var what := play.marks[i]
			mark.position = _at(what.at, 0.07)
			var look := mark.material_override as ShaderMaterial
			look.set_shader_parameter("size", what.r)
			look.set_shader_parameter("fill", what.time / what.last)
			look.set_shader_parameter("clock", time)
			if what.has("from"):  # a cookie on its way
				var part: float = what.time / what.last
				many.put("cookie", _at((what.from as Vector2).lerp(what.at, part), 2.5 * (1.0 - part) + sin(part * PI) * 3.5), Basis(Vector3(0.5, 0.3, 0.8).normalized(), time * 7.0) * Basis.from_scale(Vector3.ONE * 2.0))
	if giant == null:
		return
	if _giant_foe:
		var foe := _giant_foe
		giant.position = _at(foe.at)
		giant.rotation.y = PI / 2.0 - foe.turn
		_spot(foe.at, foe.r * 1.7)
	giant.frame(delta, 1.0 if _giant_foe and _giant_foe.act == "walk" and moving and play.frozen <= 0.0 else 0.0)


## Things that only leave: hearts, notes, heaps of snow, an open chest.
func _leave(delta: float) -> void:
	var left: Array[Dictionary] = []
	for one in _old:
		one.time += delta
		if one.time >= one.last:
			if one.has("node"):
				(one.node as Node3D).hide()
			continue
		one.at += one.way * delta
		var size: float = one.size * minf(1.0, (one.last - one.time) * 3.0)
		if one.get("open", false):
			if not one.has("node"):
				one.node = _model(one.id)
			var node: Node3D = one.node
			node.show()
			node.position = one.at
			node.scale = Vector3.ONE * size
			var lid := node.find_child("Lid*", true, false) as Node3D
			if lid:
				lid.rotation.x = -1.7 * minf(1.0, one.time * 5.0)
		elif one.id == "heap":
			many.put("heap", one.at, Basis.from_scale(Vector3(size, size * 0.8, size)))
		else:
			many.put(one.id, one.at, Basis(Vector3.RIGHT, -0.5) * Basis(Vector3.UP, sin(one.time * 7.0) * 0.4) * Basis.from_scale(Vector3.ONE * size))
		left.append(one)
	_old = left


## The penguin has thrown something.
func throw(shot: HugsShot) -> void:
	var way := shot.way if shot.way != Vector2.ZERO else shot.goal - shot.from
	if shot.who != play.species:
		if is_instance_valid(pal):
			BattleMoves.throw(pal, _pal_style)
		return
	if _aimed > THROWN_FOR - 0.05:  # a fan of balls is one throw
		return
	_aim = way.normalized()
	_aimed = THROWN_FOR
	_kick = 1.4 if shot.mighty else 1.0
	BattleMoves.throw(runner, _style)
	bits.burst(_at(play.at + _aim * 0.5, 0.75), 5, Color("#eaf6ff"), 2.6, 0.15, 0.3)


## Everybody comes for the great hug at the end.
func gather(delta: float) -> void:
	var i := 0
	for foe in play.foes:
		if foe.giant != "":
			continue
		var ring := 0.75 + 0.62 * floorf(sqrt(i / 3.0))
		var goal := play.at + Vector2.from_angle(i * 2.399) * ring * 1.05
		var way := goal - foe.at
		foe.bubble = 0.0
		foe.held = 0.0
		foe.high = 0.0
		foe.slow = 0.0
		foe.phase += delta * 8.0
		foe.at = foe.at.move_toward(goal, delta * 6.0)
		foe.turn = (play.at - foe.at).angle()
		foe.hug = move_toward(foe.hug, 1.0, delta * 3.0)
		i += 1
