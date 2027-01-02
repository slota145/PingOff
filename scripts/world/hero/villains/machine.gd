class_name VillainMachine
extends HeroRobot
## The picture of a great foe: its machine, and who sits in it. What moves how is said in mors.gd, frost.gd and gull.gd; the rules are in hero_villains.gd.

const BOOM := 2.5

var who: HeroVillains.Villain
var view: HeroView
## The one who sits in it, and its parts.
var rider: Node3D
var _limbs: Dictionary[String, Node3D] = {}
## Part of the rules: what one sees of it.
var _pieces: Dictionary[String, Array] = {}
var _flash: Dictionary[String, float] = {}
## What has fallen off and flies: {node, speed, spin, time}
var _junk: Array[Dictionary] = []
var _smoke := 0.0
var _pain := 0.0
var _laugh := 0.0
var _last := 0.0
var _chute: Node3D
var _boomed := false

static var _white: StandardMaterial3D
static var _golden: StandardMaterial3D
static var _pane: StandardMaterial3D


static func of(villain: HeroVillains.Villain, view_: HeroView) -> VillainMachine:
	var out := (load("res://scripts/world/hero/villains/%s.gd" % villain.id) as GDScript).new() as VillainMachine
	out.who = villain
	out.view = view_
	return out


static func _sheen(color: Color) -> StandardMaterial3D:
	var out := StandardMaterial3D.new()
	out.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	out.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	out.albedo_color = color
	return out


const SHADOWS: Array[String] = ["Body", "BootL", "BootR", "Turret", "Balloon", "Basket"]


func _shine(part: MeshInstance3D) -> void:
	if not str(part.name) in SHADOWS:
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in part.mesh.get_surface_count():
		var look := part.mesh.surface_get_material(i) as StandardMaterial3D
		if look and look.resource_name == "glass":
			if _pane == null:
				_pane = StandardMaterial3D.new()
				_pane.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				_pane.albedo_color = Color(0.72, 0.93, 1.0, 0.24)
				_pane.roughness = 0.1
			part.mesh.surface_set_material(i, _pane)
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif look and look.resource_name != "paint_glow":
			part.mesh.surface_set_material(i, metal())


func _seat(id: String, on: Node3D, at: Vector3, size: float) -> void:
	rider = CityKit.make(id)
	for part: MeshInstance3D in rider.find_children("*", "MeshInstance3D", true, false):
		_limbs[str(part.name)] = part
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	on.add_child(rider)
	rider.position = at
	rider.scale = Vector3.ONE * size


func hurt(part: String, hard: float) -> void:
	_flash[part] = 0.09
	_pain = minf(1.0, _pain + 0.25 + hard * 0.05)


func laugh() -> void:
	_laugh = 1.6


func strong() -> float:
	return _pain


## A part has broken off: it flies through the air.
func lose(part: String) -> void:
	for node: Node3D in _pieces.get(part, []):
		_throw(node, view.game.body.at)
	_pieces.erase(part)


func _throw(node: Node3D, from: Vector3) -> void:
	if node == null or not node.is_visible_in_tree():
		return
	for name: String in _parts.keys():  # never touched again
		if _parts[name] == node:
			_parts.erase(name)
	if node is GeometryInstance3D:
		(node as GeometryInstance3D).material_overlay = null
	var where := node.global_transform
	node.reparent(self)
	node.top_level = true
	node.global_transform = where
	var away := where.origin - Vector3(from.x, where.origin.y, from.z)
	away = away.normalized() if away.length() > 0.5 else Vector3.RIGHT
	_junk.append({"node": node, "speed": away.rotated(Vector3.UP, randf_range(-0.6, 0.6)) * randf_range(9.0, 15.0) + Vector3.UP * randf_range(13.0, 20.0), "spin": Vector3(randf_range(-4, 4), randf_range(-3, 3), randf_range(-4, 4)), "time": 0.0})


func _fly_junk(delta: float) -> void:
	for one in _junk.duplicate():
		var node: Node3D = one.node
		one.time += delta
		one.speed.y -= 32.0 * delta
		node.global_position += one.speed * delta
		node.global_basis = Basis.from_euler(one.spin * delta) * node.global_basis
		if randf() < 0.35:
			view.puff(node.global_position, 1, 1.0, Color(0.45, 0.47, 0.53), 0.7, 0.7)
		if one.speed.y < 0.0 and node.global_position.y < 2.0 or one.time > 3.5:
			view.puff(node.global_position, 22, 12.0, Color.WHITE, 0.4, 0.8, 80.0)
			view.puff(node.global_position, 10, 12.0, HeroView.GOLD, 0.24, 0.8, 80.0)
			view.wave(Vector3(node.global_position.x, 0.5, node.global_position.z), Vector3.UP, Color.WHITE, 9.0, 0.4)
			_junk.erase(one)
			node.queue_free()


func show_at(delta: float, _body: HeroBody = null) -> void:
	_time += delta
	_pain = maxf(0.0, _pain - delta * 2.5)
	_laugh = maxf(0.0, _laugh - delta)
	transform = Transform3D(Basis(Vector3.UP, who.turn), who.at)
	_move(delta)
	_act(delta)
	if _pain > 0.0 and who.state != "beaten":
		position += Vector3(sin(_time * 71.0), 0, cos(_time * 63.0)) * 0.22 * _pain
	_light(delta)
	_fly_junk(delta)
	if who.state == "beaten":
		_perish(delta)
	elif who.state != "come":
		_smoke -= delta
		if _smoke <= 0.0:
			_smoke = 0.22
			for part in who.parts:
				if part.health < part.full * 0.5 and not part.gone and part.id not in ["birds_l", "birds_r"]:
					view.puff(part.at + Vector3(0, 1.5, 0), 2, 3.0, Color(0.42, 0.44, 0.5), 0.9, 1.1, 30.0)
				elif part.gone and randf() < 0.3 and who.id != "gull":
					view.puff(part.at, 3, 6.0, HeroView.GOLD, 0.14, 0.5, 180.0)


## What can be hit shines golden while the machine rests; what was just hit is white for a moment.
func _light(delta: float) -> void:
	if _white == null:
		_white = _sheen(Color(1, 1, 1, 0.8))
		_golden = _sheen(Color(1.0, 0.75, 0.2, 0.3))
		_golden.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_golden.albedo_color.a = 0.20 + 0.16 * sin(_time * 9.0)
	for id in _pieces:
		_flash[id] = maxf(0.0, _flash.get(id, 0.0) - delta)
		var part := who.part(id)
		var ripe := who.state == "open" and part and not (part.locked and who.parts.any(func(one: HeroVillains.Part) -> bool: return not one.gone and not one.locked))
		for node: Node3D in _pieces[id]:
			if node is GeometryInstance3D:
				(node as GeometryInstance3D).material_overlay = _white if _flash[id] > 0.0 else _golden if ripe else null


## How the machine moves.
func _move(_delta: float) -> void:
	pass


## The one inside: waves, laughs, is shaken and gets dizzy.
func _act(_delta: float) -> void:
	if rider == null or who.state == "beaten" and _boomed:
		return
	var merry := minf(_laugh * 2.0, 1.0)
	var dizzy := 1.0 if who.state == "open" else 0.0
	var beat := sin(_time * 17.0) * merry
	rider.rotation = Vector3(0.05 * beat - 0.12 * merry, 0, 0.12 * sin(_time * 4.0) * dizzy + 0.16 * sin(_time * 50.0) * _pain)
	_limbs.Head.rotation = Vector3(-0.3 * merry + 0.12 * beat, 0.25 * sin(_time * 1.3) * (1.0 - dizzy), 0.0) if dizzy == 0.0 else Vector3(0.25 * sin(_time * 6.0), 0.35 * cos(_time * 6.0), 0.25 * cos(_time * 6.0))
	var point := 1.0 if who.state in ["aim", "do"] else 0.0
	_limbs.ArmR.rotation = Vector3(-1.5 * point, 0, 2.1 * merry + 0.25 * sin(_time * 12.0) * merry + 0.3 * point)
	_limbs.ArmL.rotation = Vector3(0, 0, -0.5 * merry - 1.9 * dizzy - 0.2 * sin(_time * 9.0) * dizzy)


# --- the end ---

## It shakes and smokes, flies to pieces, and whoever sat in it floats away on a parachute.
func _perish(delta: float) -> void:
	var t := who.time
	if not _boomed:
		var k := t / BOOM
		position += Vector3(sin(_time * 67.0), absf(sin(_time * 31.0)), cos(_time * 59.0)) * 0.45 * k
		_last -= delta
		if _last <= 0.0:
			_last = lerpf(0.34, 0.1, k)
			var at := who.place(randf_range(-4, 4), randf_range(3, 14), randf_range(-4, 4))
			view.puff(at, 12, 11.0, HeroView.GOLD, 0.3, 0.6, 180.0)
			view.puff(at, 8, 6.0, Color(0.45, 0.47, 0.53), 0.9, 0.9, 180.0)
			view.wave(at, view.eye - at, Color("#fff0b0"), 4.0, 0.25)
			Sounds.play(self, "site_block", -8.0, randf_range(0.8, 1.4))
		if t >= BOOM:
			_boomed = true
			_burst()
	elif is_instance_valid(rider):
		var s := t - BOOM
		rider.top_level = true
		var up := 13.0 + 18.0 * (1.0 - exp(-2.6 * s)) - 1.9 * s
		rider.global_position = who.place(0, 0, 0) * Vector3(1, 0, 1) + Vector3(2.5 * sin(s * 1.6), up + (who.at.y if who.flies() else 0.0), 2.0 * s)
		rider.global_basis = (Basis(Vector3.UP, atan2(view.eye.x - who.at.x, view.eye.z - who.at.z)) * Basis(Vector3.BACK, 0.22 * sin(s * 3.2))).scaled(Vector3.ONE * 1.7)
		_limbs.ArmR.rotation = Vector3(0, 0, 2.3 + 0.5 * sin(s * 11.0))
		_limbs.ArmL.rotation = Vector3(0, 0, -2.2)
		_limbs.Head.rotation = Vector3(-0.1, 0, 0.12 * sin(s * 5.0))
		if _chute:
			_chute.scale = Vector3.ONE * clampf((s - 0.35) * 3.0, 0.02, 1.0)


func _burst() -> void:
	var at := who.at + Vector3(0, 8.0, 0)
	Sounds.play(self, "site_slam", -1.0)
	Sounds.play(self, "foe_break", -2.0, 0.85)
	for k in 3:
		view.wave(at, [Vector3.UP, view.eye - at, Vector3(1, 1, 0)][k], [Color.WHITE, Color("#ffd98a"), Color("#ffb35c")][k], 26.0 - 4.0 * k, 0.6)
	view.puff(at, 60, 26.0, HeroView.GOLD, 0.45, 1.1, 180.0)
	view.puff(at, 50, 18.0, Color.WHITE, 1.0, 1.1, 180.0)
	view.puff(at, 24, 14.0, Color(0.45, 0.47, 0.53), 1.3, 1.2, 180.0)
	for id: String in _pieces.keys():
		lose(id)
	var on := rider.global_transform
	rider.reparent(self)
	rider.top_level = true
	rider.global_transform = on
	_chute = CityKit.make("foe_chute")
	rider.add_child(_chute)
	_chute.scale = Vector3.ONE * 0.02
	_scatter()
	Buzz.go(120)


## Everything that is left flies away.
func _scatter() -> void:
	for name: String in _parts.keys():
		var node: Node3D = _parts.get(name)
		if node and is_instance_valid(node) and not node.is_queued_for_deletion() and not _junk.any(func(one: Dictionary) -> bool: return one.node == node):
			if node.get_children().any(func(one: Node) -> bool: return one is MeshInstance3D):
				for child in node.get_children():
					if child is MeshInstance3D:
						_throw(child, who.at)
			_throw(node, who.at + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3)))
	_parts.clear()
