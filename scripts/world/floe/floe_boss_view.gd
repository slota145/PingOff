class_name FloeBossView
extends Node3D
## Everything there is to see of the fight with the snowman king (FloeBoss): himself, his small helpers, the orange signs on the snow that show what
## comes, giant snowballs, the wave, the carrot, the two cannons and the chest at the end.

const DANGER := Color("#ff7a14")
const GOOD := Color("#2fd35a")
const HEAPS := 60
const THROWN := 0.6

var floe: Floe
var boss: FloeBoss
var king: FloeKing
var _imps: Dictionary[int, Node3D] = {}
var _signs: Dictionary[int, Node3D] = {}
var _balls: Dictionary[int, MeshInstance3D] = {}
var _wave: MultiMeshInstance3D
var _wave_line: MeshInstance3D
var _carrots: Array[Node3D] = []
var _flying: Node3D
var _cannons: Array[Dictionary] = []
var _time := 0.0
var _snore := 0.0
var _clank := 0.0
static var _meshes: Dictionary[String, Mesh] = {}


func set_up(scene: Floe, game: FloeBoss) -> void:
	floe = scene
	boss = game
	king = FloeKing.new()
	add_child(king)
	king.set_up(boss)
	_wave = MultiMeshInstance3D.new()
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = FloeKit.mesh("boss_wave")
	many.instance_count = HEAPS
	for i in HEAPS:
		many.set_instance_color(i, Color.WHITE)
		many.set_instance_custom_data(i, Color.WHITE)
	_wave.multimesh = many
	_wave.custom_aabb = AABB(Vector3(-40, -5, -40), Vector3(80, 20, 80))
	_wave.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_wave.hide()
	add_child(_wave)
	_wave_line = _sheet("line", DANGER)
	_wave_line.hide()
	for i in boss.cannons.size():
		_cannon(i)
	boss.acted.connect(_on_acted)
	boss.king_hit.connect(_on_king_hit)
	boss.stage_done.connect(_on_stage)
	boss.crashed.connect(_on_crashed)
	boss.waved.connect(_on_waved)
	boss.sneezed.connect(_on_sneezed)
	boss.carrot_stuck.connect(_on_stuck)
	boss.imp_came.connect(_on_imp)
	boss.imp_gone.connect(_on_imp_gone)
	boss.clinked.connect(func(imp: FloeFighter) -> void: _sound("ice_thaw", imp.at, -16.0, 1.5))
	boss.cannon_shot.connect(_on_cannon)
	boss.boomed.connect(_on_boom)
	boss.hugged.connect(_on_hug)


func _sound(clip: String, at: Vector3, volume := -6.0, pitch := 1.0) -> void:
	floe._sound_at(clip, at, volume + 5.0, pitch)  # the arena is small and he is big


# --- signs on the snow ---

## disc: a ring with marks all round, like a target; fill: what fills it; line: a thin ring; road: a strip along +z with arrows.
static func sign_mesh(kind: String) -> Mesh:
	if _meshes.has(kind):
		return _meshes[kind]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var band := func(from: float, to: float, a: float, b: float, clear: float) -> void:
		var parts := maxi(1, int((b - a) * 10.0))
		for i in parts:
			var u := lerpf(a, b, float(i) / parts)
			var v := lerpf(a, b, float(i + 1) / parts)
			for one: Vector2 in [Vector2(u, from), Vector2(v, from), Vector2(u, to), Vector2(v, from), Vector2(v, to), Vector2(u, to)]:
				tool.set_color(Color(1, 1, 1, clear))
				tool.add_vertex(Vector3(cos(one.x), 0, sin(one.x)) * one.y)
	match kind:
		"disc":
			band.call(0.90, 1.0, 0.0, TAU, 1.0)
			band.call(0.58, 0.66, 0.0, TAU, 0.95)
			for i in 12:
				band.call(0.70, 0.86, i * TAU / 12.0 - 0.05, i * TAU / 12.0 + 0.05, 0.95)
			band.call(0.0, 0.90, 0.0, TAU, 0.22)
		"fill":
			band.call(0.0, 1.0, 0.0, TAU, 0.42)
		"line":
			band.call(0.965, 1.0, 0.0, TAU, 0.95)
		"road":
			var quad := func(a: Vector2, b: Vector2, c: Vector2, d: Vector2, clear: float) -> void:
				for one: Vector2 in [a, b, c, a, c, d]:
					tool.set_color(Color(1, 1, 1, clear))
					tool.add_vertex(Vector3(one.x, 0, one.y))
			var w := FloeBoss.CARROT_WIDE
			var far := FloeBoss.CARROT_FAR
			quad.call(Vector2(-w, 0), Vector2(w, 0), Vector2(w, far), Vector2(-w, far), 0.22)
			for side: float in [-1.0, 1.0]:
				quad.call(Vector2(side * w, 0), Vector2(side * (w - 0.22), 0), Vector2(side * (w - 0.22), far), Vector2(side * w, far), 1.0)
			for i in 9:
				var z := 1.2 + i * 3.0
				for side: float in [-1.0, 1.0]:
					quad.call(Vector2(0, z + 1.1), Vector2(0, z + 0.5), Vector2(side * 0.85, z - 0.4), Vector2(side * 0.85, z + 0.2), 0.95)
	_meshes[kind] = tool.commit()
	return _meshes[kind]


func _sheet(kind: String, color: Color, to: Node3D = self) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = sign_mesh(kind)
	node.material_override = FloeKing.film(color)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	to.add_child(node)
	return node


func _show_signs() -> void:
	var there := {}
	for one in boss.dangers:
		var id: int = one.id
		if not one.kind in ["ball", "hop", "carrot", "imp"] or one.kind == "carrot" and one.t > one.long:
			continue
		there[id] = true
		var part := clampf(float(one.t) / float(one.long), 0.0, 1.0)
		if not _signs.has(id):
			var node := Node3D.new()
			add_child(node)
			var at: Vector2 = one.at
			if one.kind == "carrot":
				node.position = Vector3(at.x, FloeArena.COURT + 0.10, at.y)
				node.rotation.y = atan2(one.way.x, one.way.y)
				_sheet("road", DANGER, node)
			else:
				node.position = Vector3(at.x, boss.land.ground(at, FloeBoss.COURT_FEET) + 0.11, at.y)
				_sheet("disc", DANGER if one.kind != "imp" else Color("#4a8dff"), node)
				_sheet("fill", Color("#ff3d14") if one.kind != "imp" else Color("#4a8dff"), node).position.y = 0.02
			_signs[id] = node
		var sign_ := _signs[id]
		if one.kind == "carrot":
			sign_.scale = Vector3(1.0 + 0.06 * sin(_time * 14.0 * (0.4 + part)), 1, smoothstep(0.0, 0.3, part) * 0.999 + 0.001)
		else:
			sign_.scale = Vector3.ONE * float(one.r) * smoothstep(0.0, 0.14, part) * (1.0 + 0.03 * sin(_time * 12.0))
			(sign_.get_child(1) as Node3D).scale = Vector3.ONE * maxf(0.02, part)
		if one.kind == "ball":
			_fly_ball(one)
	for id: int in _signs.keys():
		if not there.has(id):
			_signs[id].queue_free()
			_signs.erase(id)
	for id: int in _balls.keys():
		if not there.has(id):
			_balls[id].queue_free()
			_balls.erase(id)


func _fly_ball(one: Dictionary) -> void:
	if one.t < THROWN:
		return
	var id: int = one.id
	if not _balls.has(id):
		var node := MeshInstance3D.new()
		node.mesh = FloeKit.mesh("boss_ball")
		add_child(node)
		node.set_meta("from", king.hand())
		_balls[id] = node
		_sound("throw", king.hand(), -3.0, 0.6)
	var part := clampf((float(one.t) - THROWN) / maxf(0.1, float(one.long) - THROWN), 0.0, 1.0)
	var from: Vector3 = _balls[id].get_meta("from")
	var to := Vector3(one.at.x, FloeArena.COURT + 1.0, one.at.y)
	var at := from.lerp(to, part)
	at.y += 7.0 * 4.0 * part * (1.0 - part)
	_balls[id].position = at
	_balls[id].rotation = Vector3(0.6 - 1.2 * part, atan2(to.x - from.x, to.z - from.z), 0.15 * sin(_time * 9.0))
	_balls[id].scale = Vector3.ONE * lerpf(0.9, 1.25, minf(1.0, part * 2.0))


# --- every frame ---

func pose(delta: float) -> void:
	_time += delta
	king.pose(delta)
	_show_signs()
	_show_wave()
	_show_carrot(delta)
	_show_imps(delta)
	_show_cannons(delta)
	if boss.asleep:
		_snore -= delta
		if _snore <= 0.0:
			_snore = 3.2
			_sound("boss_snore", king.position, -4.0)


func _show_wave() -> void:
	var waves := boss.dangers.filter(func(one: Dictionary) -> bool: return one.kind == "wave")
	_wave.visible = not waves.is_empty()
	_wave_line.visible = _wave.visible
	if waves.is_empty():
		return
	var one: Dictionary = waves[-1]
	var r: float = one.r
	var tall := smoothstep(FloeBoss.WAVE_FAR, FloeBoss.WAVE_FAR - 4.0, r)
	for i in HEAPS:
		var a := i * TAU / HEAPS
		var at := (one.at as Vector2) + Vector2.from_angle(a) * r
		var land := FloeArena.inside(at, FloeArena.BOSS) > 0.6
		var big := Vector3(maxf(0.55, r * TAU / HEAPS / 1.25), 1.0 + 0.22 * sin(i * 2.4 + _time * 9.0), 1.0) * (tall if land else 0.001)
		_wave.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, PI / 2.0 - a) * Basis.from_scale(big), Vector3(at.x, FloeArena.COURT + 0.02, at.y)))
	_wave_line.position = Vector3(one.at.x, FloeArena.COURT + 0.12, one.at.y)
	_wave_line.scale = Vector3.ONE * (r + 0.75)
	_wave_line.visible = tall > 0.5


func _show_carrot(delta: float) -> void:
	for one in boss.dangers:
		if one.kind == "carrot" and one.t >= one.long:
			if not _flying:
				_flying = MeshInstance3D.new()
				(_flying as MeshInstance3D).mesh = FloeKit.mesh("boss_carrot")
				add_child(_flying)
				_flying.rotation.y = atan2(one.way.x, one.way.y)
			var at: Vector2 = one.at + one.way * float(one.gone)
			_flying.position = Vector3(at.x, FloeArena.COURT + 1.0 + 2.4 * exp(-0.35 * float(one.gone)), at.y)
			_flying.rotate_object_local(Vector3.BACK, delta * 14.0)
			_flying.scale = Vector3.ONE * 1.15
			if fmod(_time, 0.05) < delta:
				Puff.burst(floe, _flying.position, 3, 60.0, 2.0, Color("#ffb070"), 0.10, 0.4)
	for i in range(_carrots.size() - 1, -1, -1):
		if not is_instance_valid(_carrots[i]):
			_carrots.remove_at(i)


func _show_imps(delta: float) -> void:
	for imp in boss.imps:
		if not _imps.has(imp.index):
			continue
		var node := _imps[imp.index]
		var cheer := imp.state == "cheer"
		var goes := Vector2(imp.move.x, imp.move.z).length() > 0.4 and imp.floor
		var beat := _time * 9.0 + imp.index
		node.position = imp.at + Vector3(0, absf(sin(beat)) * (0.10 if goes else 0.35 if cheer else 0.0), 0)
		node.rotation = Vector3(0.0, imp.yaw, 0.10 * sin(beat) if goes or cheer else 0.0)
		var hit: float = maxf(0.0, float(node.get_meta("hit", 0.0)) - delta * 5.0)
		node.set_meta("hit", hit)
		(node.get_child(0) as Node3D).scale = Vector3(1.0 + 0.15 * hit, 1.0 - 0.18 * hit, 1.0 + 0.15 * hit)


# --- cannons ---

func _cannon(i: int) -> void:
	var node := Node3D.new()
	node.position = boss.cannons[i].at
	node.rotation.y = atan2(-node.position.x, -node.position.z)
	add_child(node)
	for kind: String in ["cannon_base", "cannon_barrel"]:
		var part := MeshInstance3D.new()
		part.mesh = FloeKit.mesh(kind)
		node.add_child(part)
	var barrel := node.get_child(1) as MeshInstance3D
	barrel.position.y = 1.25
	barrel.rotation.x = -0.12
	var ring := _sheet("disc", GOOD, node)
	ring.position.y = 0.06
	var fill := _sheet("fill", GOOD, node)
	fill.position.y = 0.08
	_cannons.append({"node": node, "barrel": barrel, "ring": ring, "fill": fill, "kick": 0.0, "shot": null})


func _show_cannons(delta: float) -> void:
	_clank -= delta
	for i in _cannons.size():
		var look := _cannons[i]
		var cannon := boss.cannons[i]
		var ready_: bool = cannon.wait <= 0.0 and boss.phase < 2
		var load_: float = cannon.load
		look.kick = maxf(0.0, float(look.kick) - delta * 1.8)
		(look.ring as Node3D).visible = ready_
		(look.ring as Node3D).scale = Vector3.ONE * FloeBoss.CANNON_NEAR * (1.0 + 0.04 * sin(_time * 5.0))
		(look.fill as Node3D).visible = ready_ and load_ > 0.01
		(look.fill as Node3D).scale = Vector3.ONE * FloeBoss.CANNON_NEAR * maxf(0.02, load_)
		var barrel: MeshInstance3D = look.barrel
		barrel.position = Vector3(0, 1.25, -0.5 * float(look.kick)) + Vector3(0.05 * sin(_time * 40.0), 0, 0) * load_
		barrel.scale = Vector3.ONE * (1.0 + 0.10 * load_ * (0.5 + 0.5 * sin(_time * 14.0)))
		if cannon.crew > 0 and _clank < 0.0:
			_clank = 0.32
			_sound("floe_crank", cannon.at, -12.0, 0.8 + load_)
		var shot := look.shot as MeshInstance3D
		if shot:
			var flies := boss.dangers.filter(func(one: Dictionary) -> bool: return one.kind == "boom" and one.cannon == i)
			if flies.is_empty():
				shot.queue_free()
				look.shot = null
				continue
			var part := clampf(float(flies[0].t) / FloeBoss.CANNON_FLY, 0.0, 1.0)
			shot.position = ((look.node as Node3D).position + Vector3(0, 1.4, 0)).lerp(boss.king.at + Vector3(0, boss.king.tall * 0.45, 0), part) + Vector3(0, 6.0 * part * (1.0 - part), 0)
			shot.rotate_x(delta * 9.0)
			Puff.burst(floe, shot.position, 3, 90.0, 1.5, Color("#ffd23c"), 0.16, 0.5)


func _on_cannon(i: int) -> void:
	var look := _cannons[i]
	look.kick = 1.0
	var shot := MeshInstance3D.new()
	shot.mesh = FloeKit.mesh("boss_ball")
	shot.scale = Vector3.ONE * 0.62
	add_child(shot)
	look.shot = shot
	var node := look.node as Node3D
	var mouth := node.to_global(Vector3(0, 1.45, 1.7))
	Puff.burst(floe, mouth, 40, 40.0, 9.0, Color("#f6fbff"), 0.22, 0.9, node.global_basis.z, -2.0)
	floe._sparks.flash(mouth, Color("#ffc52e"), 1.5, 0.35)
	_sound("boss_cannon", node.position, 0.0)
	floe._shake = maxf(floe._shake, 0.8)
	if boss.cannons[i].by == boss.me:
		floe.hud.shout("FLOE_BOOM", Color("#ffd23c"), true)


func _on_boom(at: Vector3) -> void:
	for color: Color in [Color("#f6fbff"), Color("#ffd23c"), Color("#7fd8ff")]:
		Puff.burst(floe, at, 40, 90.0, 12.0, color, 0.26, 1.2)
	floe._sparks.flash(at, Color("#ff8a1f"), 3.2, 0.6)
	_sound("snow_boom", at, 0.0, 0.75)
	king.hit(true)
	floe._shake = 1.2


# --- what happens ---

func _on_acted(kind: String) -> void:
	match kind:
		"ball":
			_sound("boss_grumble", king.position, -5.0, randf_range(0.95, 1.1))
		"wave":
			_sound("jump", king.position, -4.0, 0.5)
		"carrot":
			_sound("boss_aah", king.position, -2.0, 1.0)
		"imps":
			_sound("whistle", king.position, -8.0, 0.8)
		"dizzy":
			_sound("boss_dizzy", king.position, -2.0)
			if floe.state == "run":
				floe.hud.shout("FLOE_DIZZY", Color("#ffe14d"))


func _on_king_hit(by: FloeFighter, weak: bool, at: Vector3, _much: float) -> void:
	king.hit(weak)
	if by == boss.me:
		floe.hud.status.hit()
		Sounds.play(floe, "snow_hit", -8.0, 1.5 if weak else 1.1)
		if weak:
			Sounds.play(floe, "gold_ting", -13.0, randf_range(1.0, 1.25))
	if weak:
		floe._sparks.flash(at, Color("#ffd21f"), 0.8, 0.3)
		Puff.burst(floe, at, 8, 90.0, 5.0, Color("#ffe04a"), 0.10, 0.6)


func _on_stage(stage: int) -> void:
	if stage == 1:
		king.undress()
		_sound("boss_shatter", king.position, 0.0)
		floe._shake = 1.0
		for i in 5:
			Puff.burst(floe, king.position + Vector3(0, 1.5 + i * 1.0, 0), 22, 90.0, 10.0, [Color("#8fdcf7"), Color("#c9f1fc"), Color("#5fb0dc")][i % 3], 0.30, 1.5)
		floe.hud.shout("FLOE_ARMOR", Color("#9fe6ff"), true)
		return
	king.shrink()
	_sound("snow_pop", king.position, 0.0, 0.7)
	_sound("boss_giggle", king.position, 0.0)
	for i in 4:
		Puff.burst(floe, king.position + Vector3(0, 1.0 + i * 1.4, 0), 40, 90.0, 8.0, Color("#f6fbff"), 0.34, 1.3)
	floe.hud.shout("FLOE_HUG", Color("#ff9ac0"), true)


func _on_crashed(at: Vector3) -> void:
	_sound("snow_boom", at, -3.0, 0.8)
	Puff.burst(floe, at + Vector3(0, 0.4, 0), 46, 75.0, 9.0, Color("#f6fbff"), 0.26, 1.1)
	floe._sparks.flash(at + Vector3(0, 0.6, 0), DANGER, 1.6, 0.4)
	floe._shake = maxf(floe._shake, clampf(1.5 - floe._near(at) / 14.0, 0.0, 1.0))


func _on_waved(at: Vector3) -> void:
	_sound("boss_stomp", at, 0.0)
	Puff.burst(floe, at + Vector3(0, 0.3, 0), 50, 85.0, 9.0, Color("#eaf6ff"), 0.24, 1.0)
	floe._shake = maxf(floe._shake, 0.9)


func _on_sneezed() -> void:
	_sound("boss_choo", king.position, 0.0)
	Puff.burst(floe, king.head_at() + king.global_basis.z * 1.6, 40, 28.0, 14.0, Color("#eaf6ff"), 0.20, 0.7, king.global_basis.z, -4.0)


func _on_stuck(at: Vector3) -> void:
	if _flying:
		_flying.queue_free()
		_flying = null
	var node := Node3D.new()
	add_child(node)
	node.position = at
	var carrot := MeshInstance3D.new()
	carrot.mesh = FloeKit.mesh("boss_carrot")
	carrot.rotation = Vector3(PI / 2.0 - 0.35, atan2(at.x, at.z), 0)
	carrot.position.y = 0.55
	node.add_child(carrot)
	var snow := MeshInstance3D.new()
	snow.mesh = FloeKit.mesh("carrot_snow")
	node.add_child(snow)
	_carrots.append(node)
	Puff.burst(floe, at + Vector3(0, 0.5, 0), 24, 70.0, 5.0, Color("#f6fbff"), 0.14, 0.8)
	_sound("snow_flop", at, -4.0)
	var shake := carrot.create_tween()
	shake.tween_property(carrot, "rotation:z", 0.25, 0.06)
	shake.tween_property(carrot, "rotation:z", -0.18, 0.09)
	shake.tween_property(carrot, "rotation:z", 0.0, 0.12)
	var end := node.create_tween()
	end.tween_interval(3.4)
	end.tween_property(node, "scale", Vector3.ONE * 0.01, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	end.tween_callback(node.queue_free)


func _on_imp(imp: FloeFighter) -> void:
	var node := Node3D.new()
	add_child(node)
	var body := MeshInstance3D.new()
	body.mesh = FloeKit.mesh(imp.species)
	body.material_overlay = FloeGlow.edge(FloeGlow.FOE)
	node.add_child(body)
	var shadow := MeshInstance3D.new()
	shadow.mesh = SlideTrack._shadow_mesh(0.6)
	shadow.position.y = 0.06
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(shadow)
	node.position = imp.at
	_imps[imp.index] = node
	node.scale = Vector3.ONE * 0.1
	node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Puff.burst(floe, imp.at + Vector3(0, 0.3, 0), 22, 70.0, 5.0, Color("#f6fbff"), 0.15, 0.7)
	_sound("snow_pop", imp.at, -7.0)


func hit_imp(imp: FloeFighter) -> void:
	if _imps.has(imp.index):
		_imps[imp.index].set_meta("hit", 1.0)


func _on_imp_gone(imp: FloeFighter, by: FloeFighter) -> void:
	if not _imps.has(imp.index):
		return
	_imps[imp.index].queue_free()
	_imps.erase(imp.index)
	Puff.burst(floe, imp.at + Vector3(0, 0.7, 0), 34, 90.0, 6.0, Color("#f6fbff"), 0.18, 0.9)
	floe._sparks.flash(imp.at + Vector3(0, 0.8, 0), Color("#5fd0ff"), 1.0, 0.35)
	_sound("snow_pop", imp.at, -5.0, 1.3)
	if by == boss.me:
		Sounds.play(floe, "success", -12.0, 1.2)


func _on_hug() -> void:
	_sound("boss_giggle", king.position, 2.0, 1.1)
	Sounds.play(floe, "heart_back", -4.0)
	for i in 3:
		Puff.burst(floe, king.position + Vector3(0, 1.2 + 0.5 * i, 0), 16, 80.0, 5.0, Color("#ff7fb0"), 0.16, 1.6)
	var side := boss.king.ground_at() + Vector2(-sin(boss.me.yaw), -cos(boss.me.yaw)) * -2.4 + Vector2.from_angle(-boss.me.yaw) * 0.5
	var chest := MeshInstance3D.new()
	chest.mesh = FloeKit.mesh("boss_chest")
	add_child(chest)
	chest.position = Vector3(side.x, boss.land.ground(side, FloeBoss.COURT_FEET), side.y)
	chest.rotation.y = boss.me.yaw - PI * 0.5
	chest.scale = Vector3.ONE * 0.1
	chest.create_tween().tween_property(chest, "scale", Vector3.ONE * 0.7, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Puff.burst(floe, chest.position + Vector3(0, 1.4, 0), 50, 50.0, 8.0, Color("#ffd23c"), 0.13, 1.6)
