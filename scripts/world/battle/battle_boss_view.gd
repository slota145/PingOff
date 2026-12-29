class_name BattleBossView
extends Node3D
## What one sees of the fight with the big yeti (battle_boss.gd): himself, the red places on the snow, giant snowballs, icicles, the snow wave, his slipper,
## his kids, the mug of cocoa and the chest at the end.

const FLY := 0.75
const FALL := 0.5
const LUMPS := 40

class Sheet:
	var node: MeshInstance3D
	var look: ShaderMaterial
	var mark: BattleBoss.Mark

class Child:
	var node: Node3D
	var kid: BattleBoss.Kid
	var parts: Dictionary[String, Node3D] = {}
	var walked := 0.0

var boss: BattleBoss
var effects: BattleEffects
var yeti := BattleYeti.new()
var chest: Node3D
## Asks the game to shake the picture.
signal shaken(strong: float)
var _coins := BattleCoins.new()
var _sheets: Array[Sheet] = []
## Snowballs in the air and icicles: a node for each mark.
var _balls: Array[Node3D] = []
var _icicles: Array[Node3D] = []
var _stuck: Array[float] = []
var _wave := MultiMesh.new()
var _slipper: Node3D
var _children: Array[Child] = []
var _cup: Node3D
var _time := 0.0
var _snap := 0.0
var _oof := 0.0
var _oofs := 0.0
var _snore := 0.6
var _whirr := 0.0
var _pour := 0.0
var _last := ""
var _clouds: Array[MeshInstance3D] = []


func setup(rules: BattleBoss, effects_: BattleEffects) -> void:
	boss = rules
	effects = effects_
	effects.learn(["yeti_roar", "yeti_yawn", "yeti_snore", "yeti_stomp", "yeti_dizzy", "yeti_oof", "yeti_slipper", "yeti_kid", "yeti_icicle", "safe_burst", "coin"])
	add_child(yeti)
	add_child(_coins)
	var plane := PlaneMesh.new()
	plane.size = Vector2(2, 2)
	for i in 14:
		var sheet := Sheet.new()
		sheet.node = MeshInstance3D.new()
		sheet.node.mesh = plane
		sheet.look = ShaderMaterial.new()
		sheet.look.shader = load("res://assets/shaders/battle_mark.gdshader")
		sheet.node.material_override = sheet.look
		sheet.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sheet.node.custom_aabb = AABB(Vector3(-12, -1, -12), Vector3(24, 2, 24))
		sheet.node.hide()
		add_child(sheet.node)
		_sheets.append(sheet)
	for i in 3:
		_balls.append(_hidden("yeti_ball"))
	for i in 12:
		_icicles.append(_hidden("yeti_icicle"))
		_stuck.append(0.0)
	_slipper = _hidden("yeti_slipper")
	_cup = _hidden("yeti_cup")
	_cup.scale = Vector3.ONE * 1.25
	chest = _hidden("yeti_chest")
	for i in 4:
		var child := Child.new()
		child.node = _hidden("yeti_kid")
		child.node.scale = Vector3.ONE * 1.25
		for id: String in ["Body", "ArmL", "ArmR", "LegL", "LegR", "Hat", "Scarf"]:
			child.parts[id] = child.node.find_child(id) as Node3D
		(child.parts["Hat"] if i % 2 else child.parts["Scarf"]).hide()
		_children.append(child)
	_wave.transform_format = MultiMesh.TRANSFORM_3D
	_wave.mesh = BattleMeshes._merge(BattleModel.make("yeti_wave"))
	_wave.instance_count = LUMPS
	_wave.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = _wave
	node.custom_aabb = AABB(Vector3(-16, -1, -12), Vector3(32, 6, 24))
	add_child(node)
	var white := Puff.ball(Color(1, 1, 1, 0.95), 0.2)
	for i in 3:
		var cloud := MeshInstance3D.new()
		cloud.mesh = white
		cloud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		cloud.hide()
		add_child(cloud)
		_clouds.append(cloud)
	boss.yeti_hit.connect(_on_hit)
	boss.prank_began.connect(_on_prank)
	boss.landed.connect(_on_landed)
	boss.kid_down.connect(_on_kid)
	boss.mood_changed.connect(_on_mood)
	boss.got_dizzy.connect(_on_dizzy)
	boss.cup_taken.connect(_on_cup)
	_move(0.0)


func _hidden(id: String) -> Node3D:
	var node := BattleModel.make(id)
	node.hide()
	add_child(node)
	return node


func _process(delta: float) -> void:
	_time += delta
	_move(delta)
	_paint()
	_throw_balls(delta)
	_drop_icicles(delta)
	_roll()
	_spin(delta)
	_play(delta)
	_cup.visible = boss.cup.alive
	if _cup.visible:
		var pop := minf(1.0, boss.cup.age * 3.0)
		_cup.position = Vector3(boss.cup.at.x, 0.12 + 0.10 * sin(_time * 3.5), boss.cup.at.y)
		_cup.rotation.y = 0.5 * sin(_time * 1.3)
		_cup.scale = Vector3.ONE * 1.25 * (pop + 0.35 * sin(pop * PI)) + Vector3.ONE * 0.001
	if chest.visible:
		_pour -= delta
		if boss.age > 0.0 and _pour <= 0.0 and _time - _ended < 2.0:
			_pour = 0.05
			_coins.throw(chest.position + Vector3(0, 1.0, 0.2), Vector3(0.2, 0, 1), 3, 1.25)

var _ended := 0.0


## The yeti: where he stands, what he does, what face he makes.
func _move(delta: float) -> void:
	yeti.position = Vector3(boss.at.x, 0, boss.at.y)
	var ends := boss.act in ["asleep", "change", "rise"]
	yeti.rotation.y = lerp_angle(yeti.rotation.y, 0.0 if ends else atan2(boss.facing.x, boss.facing.y), 1.0 - exp(-8.0 * delta))
	_snap = maxf(0.0, _snap - delta)
	_oof = maxf(0.0, _oof - delta)
	_oofs = maxf(0.0, _oofs - delta)
	yeti.going = 0.0
	var mood: String = ["grump", "angry", "tired"][boss.stage]
	var pose := "stand"
	match boss.act:
		"rise":
			var t := boss.age / boss.long
			if t < 0.35:
				pose = "lift"
				mood = "yawn"
			elif t < 0.92:
				yeti.going = 1.0
		"walk":
			yeti.going = clampf(boss.velocity.length() / 1.3, 0.0, 1.0)
		"prank":
			match boss.prank:
				"ball":
					pose = "lift" if _snap <= 0.0 and boss.marks.any(func(one: BattleBoss.Mark) -> bool: return one.prank == "ball" and one.left > FLY) else "throw"
					mood = "shout"
				"stomp":
					pose = "slam" if boss.wave else "raise"
				"icicles":
					pose = "roar"
					mood = "roar"
				"slipper":
					pose = "hurl" if boss.slipper else "reach"
				"kids":
					pose = "wave"
					mood = "happy"
		"dizzy":
			pose = "sit"
			mood = "dizzy"
		"change":
			pose = "roar" if boss.stage == 1 else "lift"
			mood = "roar" if boss.stage == 1 else "yawn"
			if boss.stage == 1:
				yeti.steam = 0.3
		"asleep":
			pose = "sleep"
			mood = "asleep"
	if boss.act == "asleep":
		_doze(delta)
	elif _oof > 0.0 and boss.act != "dizzy":
		mood = "oof"
	if boss.stage == 1 and boss.act == "walk" and fmod(_time, 1.6) < 0.4:
		yeti.steam = maxf(yeti.steam, 0.1)
	yeti.pose(pose)
	yeti.look(mood)
	if boss.act == "rise" and _last != "rise":
		effects.sound("yeti_yawn", -6.0)
	if boss.act == "walk" and _last == "rise":
		effects.sound("yeti_roar", -5.0)
	_last = boss.act


## White thoughts rise from his head.
func _doze(delta: float) -> void:
	_snore -= delta
	if _snore <= 0.0:
		_snore = 2.6
		effects.sound("yeti_snore", -8.0)
	for i in _clouds.size():
		var t := fmod(_time * 0.55 + i / 3.0, 1.0)
		_clouds[i].show()
		_clouds[i].position = yeti.position + Vector3(-0.9 - 0.7 * t, 2.9 + 1.5 * t, 0.4)
		_clouds[i].scale = Vector3.ONE * (0.6 + 1.6 * t) * minf(1.0, (1.0 - t) * 5.0 + 0.01)


func _paint() -> void:
	for sheet in _sheets:
		if sheet.mark and not sheet.mark in boss.marks:
			sheet.mark = null
			sheet.node.hide()
	for mark in boss.marks:
		var mine: Sheet = null
		for sheet in _sheets:
			if sheet.mark == mark:
				mine = sheet
				break
		if mine == null:
			for sheet in _sheets:
				if sheet.mark == null:
					mine = sheet
					break
			if mine == null:
				continue
			mine.mark = mark
			mine.node.position = Vector3(mark.at.x, 0.045, mark.at.y)
			mine.node.rotation.y = atan2(mark.way.x, mark.way.y) if mark.kind != "disc" else 0.0
			mine.node.show()
			var wide := mark.radius if mark.kind != "wedge" else mark.radius
			mine.node.scale = Vector3.ONE * (wide * 1.1 if mark.kind == "disc" else (mark.long if mark.kind == "lane" else wide) * 1.05)
			mine.look.set_shader_parameter("shape", {"disc": 0.0, "wedge": 1.0, "lane": 2.0}[mark.kind])
			mine.look.set_shader_parameter("size", mark.radius)
			mine.look.set_shader_parameter("angle", mark.angle)
			mine.look.set_shader_parameter("far", mark.long if mark.kind == "lane" else mark.radius)
		mine.look.set_shader_parameter("fill", clampf(1.0 - mark.left / mark.total, 0.0, 1.0))
		mine.look.set_shader_parameter("clock", _time)
		mine.look.set_shader_parameter("strong", 0.45 if mark.done else minf(1.0, (mark.total - mark.left) * 6.0))


func _throw_balls(_delta: float) -> void:
	var number := 0
	var held := false
	for mark in boss.marks:
		if mark.prank != "ball" or mark.done or number >= _balls.size():
			continue
		var ball := _balls[number]
		number += 1
		var goal := Vector3(mark.at.x, 0.6, mark.at.y)
		var from := yeti.hold.global_position
		if mark.left > FLY:  # grows in his hands
			ball.visible = not held
			held = true
			ball.position = from
			ball.rotation = Vector3(0, yeti.rotation.y + 0.3, 0)
			ball.scale = Vector3.ONE * clampf(minf((mark.total - mark.left) * 2.6, 1.0), 0.05, 1.0) * 1.15
		else:
			if not ball.has_meta("mark") or ball.get_meta("mark") != mark.get_instance_id():
				ball.set_meta("mark", mark.get_instance_id())
				ball.set_meta("from", from)
				_snap = 0.32
				effects.sound("throw", -5.0, 0.6)
			var t := 1.0 - mark.left / FLY
			ball.show()
			ball.position = (ball.get_meta("from") as Vector3).lerp(goal, t) + Vector3(0, 3.4 * 4.0 * t * (1.0 - t) * 0.6, 0)
			ball.rotation = Vector3(t * 7.0, 0.4, 0)
			ball.scale = Vector3.ONE * 1.15
	for i in range(number, _balls.size()):
		_balls[i].hide()


func _drop_icicles(delta: float) -> void:
	var number := 0
	for mark in boss.marks:
		if mark.prank != "icicles" or mark.done:
			continue
		while number < _icicles.size() and _stuck[number] > 0.0:
			number += 1
		if number >= _icicles.size():
			break
		var ice := _icicles[number]
		number += 1
		ice.visible = mark.left < FALL
		var t := clampf(mark.left / FALL, 0.0, 1.0)
		ice.position = Vector3(mark.at.x, t * t * 1.0 + t * 9.0, mark.at.y)
		ice.rotation = Vector3.ZERO
		ice.scale = Vector3.ONE
	for i in _icicles.size():
		if _stuck[i] > 0.0:
			_stuck[i] -= delta
			_icicles[i].rotation.z = 0.08 * sin(_stuck[i] * 40.0) * maxf(0.0, _stuck[i] - 0.5)
			_icicles[i].scale = Vector3.ONE * clampf(_stuck[i] * 5.0, 0.01, 1.0)
			_icicles[i].visible = _stuck[i] > 0.0
		elif i >= number:
			_icicles[i].hide()


## Lumps of snow side by side run outwards, not where a wall has stopped them.
func _roll() -> void:
	var shown := 0
	if boss.wave:
		var wave := boss.wave
		var fade := clampf((BattleBoss.WAVE_FAR - wave.gone) * 1.2, 0.05, 1.0)
		for wedge in wave.wedges:
			var count := clampi(int(2.0 * wedge.angle * wave.gone / 0.75), 2, 10)
			for i in count:
				var turn := (float(i) / (count - 1) - 0.5) * 2.0 * wedge.angle * 0.94
				var way := wedge.way.rotated(turn)
				var at := wave.at + way * wave.gone
				if shown >= LUMPS or boss.battle and (boss.battle.arena.outside(at) or not boss._free(wave.at, at)):
					continue
				var up := 0.9 + 0.35 * sin(_time * 21.0 + i * 1.9)
				_wave.set_instance_transform(shown, Transform3D(Basis(Vector3.UP, atan2(way.x, way.y)) * Basis.from_scale(Vector3(1.05, up, 1.0) * fade), Vector3(at.x, -0.05, at.y)))
				shown += 1
	_wave.visible_instance_count = shown


func _spin(delta: float) -> void:
	_slipper.visible = boss.slipper != null
	if boss.slipper:
		var here := boss.slipper.at()
		_slipper.position = Vector3(here.x, 0.75, here.y)
		_slipper.rotation = Vector3(0.25, _slipper.rotation.y + delta * 17.0, 0.1)
		_whirr -= delta
		if _whirr <= 0.0:
			_whirr = 0.7
			effects.sound("yeti_slipper", -7.0)
	else:
		_whirr = 0.0


func _play(delta: float) -> void:
	for child in _children:
		if child.kid and not child.kid in boss.kids:
			child.kid = null
			child.node.hide()
	for kid in boss.kids:
		var mine: Child = null
		for child in _children:
			if child.kid == kid:
				mine = child
		if mine == null:
			for child in _children:
				if child.kid == null:
					mine = child
			if mine == null:
				continue
			mine.kid = kid
			mine.node.show()
		var node := mine.node
		var laughs := kid.does == "home" and kid.age < 0.9
		var runs := kid.does in ["run", "home"] and not laughs and kid.age > 0.0
		mine.walked += delta * 13.0 * float(runs)
		var step := sin(mine.walked) * float(runs)
		var high := 0.0
		var lies := 0.0
		match kid.does:
			"aim":
				lies = minf(1.0, kid.age * 4.0)
			"slide":
				lies = 1.0
			"home":
				high = absf(sin(kid.age * 10.0)) * 0.45 if laughs else 0.0
		node.position = Vector3(kid.at.x, absf(step) * 0.09 + high + 0.30 * lies, kid.at.y)
		node.basis = Basis(Vector3.UP, atan2(kid.way.x, kid.way.y) if not laughs else 0.0) * Basis(Vector3.RIGHT, 1.15 * lies) * Basis(Vector3.BACK, 0.16 * step) * Basis.from_scale(Vector3.ONE * 1.25)
		mine.parts["LegL"].rotation.x = 0.8 * step + 0.5 * lies
		mine.parts["LegR"].rotation.x = -0.8 * step + 0.5 * lies
		for side: String in ["ArmL", "ArmR"]:
			var out := -1.0 if side == "ArmL" else 1.0
			mine.parts[side].rotation = Vector3(-0.7 * step * out - 1.4 * lies, 0, out * (0.2 + 1.6 * float(laughs) + 0.9 * lies))


# --- what happens ---

func _near(at: Vector2) -> float:
	return -minf(8.0, at.distance_to(boss.battle.fighters[0].at) * 0.45) if boss.battle and not boss.battle.fighters.is_empty() else 0.0


func _on_hit(much: float, by: BattleFighter, double: bool) -> void:
	yeti.hit(clampf(much * 0.8, 0.5, 1.6))
	_oof = 0.22
	var high := 1.1 if double else 1.9
	var front := (by.at - boss.at).normalized()
	var at := Vector3(boss.at.x + front.x * 1.0, high, boss.at.y + front.y * 0.9)
	effects.puff(at, Color("#f4faff"), 0.10, 4.2, 0.5, much > 2.0)
	if double:
		effects.puff(at, Color("#ffe14d"), 0.07, 5.0, 0.55)
	if by.index == 0:
		effects.sound("snow_hit", -4.0, 0.8 if double else 0.95)
		Buzz.go(26 if double else 14)
	if _oofs <= 0.0 and boss.act != "asleep":
		_oofs = 0.9
		effects.sound("yeti_oof", (-7.0 if by.index == 0 else -13.0), randf_range(0.92, 1.1))


func _on_prank(kind: String) -> void:
	match kind:
		"icicles":
			effects.sound("yeti_roar", -5.0, 1.05)
		"stomp":
			effects.sound("yeti_oof", -7.0, 0.75)
		"kids":
			effects.sound("yeti_kid", -4.0, 1.0)
			effects.sound("whistle", -12.0, 0.8)
		"slipper":
			effects.sound("yeti_oof", -9.0, 1.2)


func _on_landed(mark: BattleBoss.Mark) -> void:
	var at := Vector3(mark.at.x, 0.3, mark.at.y)
	match mark.prank:
		"ball":
			effects.puff(at, Color("#f4faff"), 0.17, 6.5, 0.8, true, 80.0)
			effects.ring(mark.at, 2.4, Color.WHITE, 0.4)
			effects.sound("snow_boom", -4.0 + _near(mark.at), 0.75)
			shaken.emit(0.6)
		"icicles":
			effects.puff(at, Color("#b8ecff"), 0.09, 4.6, 0.5)
			effects.sound("yeti_icicle", -8.0 + _near(mark.at), randf_range(0.9, 1.2), 90)
			for i in _icicles.size():
				if _icicles[i].visible and _stuck[i] <= 0.0 and Vector2(_icicles[i].position.x, _icicles[i].position.z).distance_to(mark.at) < 0.1:
					_icicles[i].position.y = -0.12
					_stuck[i] = 0.8
					break
		"stomp":
			if boss.wave and boss.wave.wedges.size() == 1:  # once, not for every wedge
				effects.ring(mark.at, 3.2, Color.WHITE, 0.4)
				effects.puff(at, Color("#f4faff"), 0.17, 6.0, 0.7, true, 85.0)
				effects.sound("yeti_stomp", -2.0)
				shaken.emit(1.0)
				Buzz.go(35)


func _on_kid(kid: BattleBoss.Kid, by: BattleFighter) -> void:
	effects.puff(Vector3(kid.at.x, 0.7, kid.at.y), Color("#f4faff"), 0.09, 4.0, 0.5)
	if kid.does == "home":
		effects.sound("yeti_kid", -6.0 + _near(kid.at), 1.15)
	elif by.index == 0:
		effects.sound("snow_hit", -7.0, 1.3)


func _on_mood(stage: int) -> void:
	effects.sound("yeti_roar" if stage == 1 else "yeti_yawn", -2.0)
	for i in 3:
		effects.ring(boss.at, 5.0 - i, [Color("#ff7a5c"), Color("#ffd23c"), Color.WHITE][i] if stage == 1 else Color("#9fdcff"), 0.5 + 0.15 * i)
	shaken.emit(0.8)
	Buzz.go(45)


func _on_dizzy() -> void:
	effects.sound("yeti_dizzy", -4.0)
	effects.puff(yeti.position + Vector3(0, 0.3, 0), Color("#f4faff"), 0.15, 4.5, 0.7, true, 85.0)
	shaken.emit(0.5)


func _on_cup(at: Vector2, who: BattleFighter) -> void:
	for color: Color in [Color("#ff7f9f"), Color("#ffe14d")]:
		effects.puff(Vector3(at.x, 0.8, at.y), color, 0.07, 3.6, 0.7, false, 60.0)
	effects.sound("heart_back", -5.0 if who.index == 0 else -13.0)


## He sleeps: his chest comes out of the snow; full of coins when the penguins have put him to bed themselves.
func ended() -> void:
	_ended = _time
	effects.sound("yeti_yawn", -3.0)
	chest.position = Vector3(boss.at.x + (2.5 if boss.at.x < 2.0 else -2.5), 0, boss.at.y + 0.3)
	chest.rotation.y = -0.3 if boss.at.x < 2.0 else 0.3
	chest.scale = Vector3.ONE * 0.01
	if boss.beaten:
		chest.show()
		var pop := chest.create_tween()
		pop.tween_property(chest, "scale", Vector3.ONE * 1.15, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		effects.sound("safe_burst", -5.0)
		effects.puff(chest.position + Vector3(0, 1.0, 0), Color("#ffd23c"), 0.12, 6.5, 0.9, true, 80.0)
