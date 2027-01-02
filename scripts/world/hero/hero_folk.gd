class_name HeroFolk
extends Node3D
## The picture of everybody who needs a hero (hero_deeds.gd): the kitten on its tree, the balloon and the chick, granny, flames, the gangs of rascals, bees and snowballs.

const FAR := 160.0
const LOVE := Color("#ff7aa8")

var game: HeroGame
var actor: HeroActor
var view: HeroView
var _shown: Dictionary[int, Dictionary] = {}
var _flames: MultiMesh
var _bees: MultiMesh
var _fans: MultiMesh
var _balls: MultiMesh
var _beam: MeshInstance3D
var _time := 0.0
var _smoke := 0.0
var _rings := 0.0
var _star: Texture2D = load("res://assets/icons/star.svg")


func build(from: HeroGame, hero: HeroActor, by: HeroView) -> void:
	game = from
	actor = hero
	view = by
	_flames = view._many("f_flame", 24, false)
	_bees = view._many_of(CityKit.mesh("f_bee", "Body"), 24, false)
	_fans = view._many_of(_both_fans(), 24, false)
	_balls = view._many_of(Puff.ball(Color("#f7fcff"), 0.34), 16, false)
	_beam = MeshInstance3D.new()
	var tube := CylinderMesh.new()
	tube.top_radius = 1.6
	tube.bottom_radius = 1.6
	tube.height = 30.0
	tube.radial_segments = 12
	tube.rings = 0
	tube.cap_top = false
	tube.cap_bottom = false
	_beam.mesh = tube
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.albedo_color = Color(LOVE, 0.34)
	look.disable_fog = true
	_beam.material_override = look
	_beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_beam.hide()
	add_child(_beam)


static func _both_fans() -> Mesh:
	var tool := SurfaceTool.new()
	for part: String in ["FanL", "FanR"]:
		tool.append_from(CityKit.mesh("f_bee", part), 0, Transform3D(Basis.IDENTITY, Vector3(-0.08 if part == "FanL" else 0.08, 0.2, -0.05)))
	var mesh := tool.commit()
	mesh.surface_set_material(0, HeroBeetle.glass())
	return mesh


func _model(id: String) -> Node3D:
	var out := CityKit.make(id)
	for part: GeometryInstance3D in out.find_children("*", "GeometryInstance3D", true, false):
		part.visibility_range_end = FAR
	return out


func _part(node: Node3D, name: String) -> Node3D:
	return node.find_child(name, true, false) as Node3D


func show_at(delta: float) -> void:
	_time += delta
	var alive: Array[int] = []
	for deed in game.deeds.deeds:
		var key := deed.get_instance_id()
		alive.append(key)
		if not _shown.has(key):
			_shown[key] = _build(deed)
		_show(deed, _shown[key], delta)
		_shade(_shown[key].nodes)
	for key: int in _shown.keys():
		if not key in alive:
			for node: Node3D in _shown[key].nodes:
				node.queue_free()
			_shown.erase(key)
	_show_flames(delta)
	_show_bees()
	var n := 0
	for ball: HeroDeeds.Ball in game.deeds.balls.slice(0, 16):
		_balls.set_instance_transform(n, Transform3D(Basis.IDENTITY, ball.at))
		n += 1
	_balls.visible_instance_count = n
	_show_beam(delta)


## Only who is near casts a shadow.
func _shade(nodes: Array) -> void:
	for node: Node3D in nodes:
		var near := node.global_position.distance_squared_to(view.eye) < (40.0 * 40.0 if nodes.size() < 7 else 18.0 * 18.0)
		if near == node.get_meta("near", true):
			continue
		node.set_meta("near", near)
		for part: GeometryInstance3D in node.find_children("*", "MeshInstance3D", true, false):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if near else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _build(deed: HeroDeeds.Deed) -> Dictionary:
	var out := {"nodes": [] as Array[Node3D]}
	var ids: Array = {"kitten": ["f_kitten", "f_chick"], "balloon": ["f_balloon", "f_chick"], "granny": ["f_granny"]}.get(deed.kind, [])
	if deed.kind == "gang":
		ids = deed.gang.map(func(who: HeroDeeds.Rascal) -> String: return who.kind)
	for id: String in ids:
		var node := _model(id)
		add_child(node)
		out.nodes.append(node)
		if deed.kind == "gang":
			var stars := Node3D.new()
			stars.name = "Stars"
			stars.hide()
			for k in 3:
				var star := Sprite3D.new()
				star.texture = _star
				star.pixel_size = 0.55 / maxf(1.0, _star.get_width())
				star.billboard = BaseMaterial3D.BILLBOARD_ENABLED
				star.position = Vector3(sin(TAU * k / 3.0), 0, cos(TAU * k / 3.0)) * 0.8
				stars.add_child(star)
			node.add_child(stars)
	return out


func _show(deed: HeroDeeds.Deed, shown: Dictionary, delta: float) -> void:
	var nodes: Array = shown.nodes
	match deed.kind:
		"kitten":
			var kitten: Node3D = nodes[0]
			var chick: Node3D = nodes[1]
			_wag(kitten)
			if deed.state == "with":
				kitten.global_transform = actor.seat(0.0)
			elif deed.state == "done":  # beside its friend
				kitten.global_transform = Transform3D(Basis(Vector3.UP, deed.turn), deed.goal + Basis(Vector3.UP, deed.turn) * Vector3(1.0, absf(sin(deed.time * 7.0)) * 0.3, 0))
			else:
				kitten.global_transform = Transform3D(Basis(Vector3.UP, deed.turn + 0.3 * sin(_time * 0.9)) * Basis.from_scale(Vector3.ONE * 1.25), deed.at + Vector3(0, absf(sin(_time * 3.0)) * 0.06, 0))
			_wait_there(chick, deed, deed.goal)
			_leave(deed, nodes)
		"balloon":
			var balloon: Node3D = nodes[0]
			var at := deed.at
			if deed.state == "with":
				at = actor.middle() + Vector3(0, 2.3, 0) - game.body.speed * 0.02
			elif deed.state == "done":
				at = deed.goal + Basis(Vector3.UP, _toward(deed.goal)) * Vector3(0.55, 1.9 + absf(sin(deed.time * 7.0)) * 0.5, 0.1)
			balloon.global_position = at if deed.state == "wait" or balloon.global_position.distance_to(at) > 30.0 else balloon.global_position.lerp(at, 1.0 - exp(-18.0 * delta))
			balloon.rotation = Vector3(clampf(-game.body.speed.z * 0.012, -0.7, 0.7), 0, clampf(game.body.speed.x * 0.012, -0.7, 0.7)) if deed.state == "with" else Vector3(0, _time * 0.5, 0.08 * sin(_time * 1.7))
			balloon.scale = Vector3.ONE * (1.5 if deed.state == "wait" else 1.0)
			_wait_there(nodes[1], deed, deed.goal)
			_leave(deed, nodes)
		"granny":
			var granny: Node3D = nodes[0]
			if deed.state == "with":
				granny.global_transform = actor.seat(0.12)
			else:
				_wait_there(granny, deed, deed.goal if deed.state == "done" else deed.at)
			_leave(deed, nodes)
		"gang":
			for k in nodes.size():
				_show_rascal(deed.gang[k], nodes[k], delta)


func _toward(at: Vector3) -> float:
	var to := game.body.at - at
	return atan2(to.x, to.z)


func _wag(kitten: Node3D) -> void:
	var tail := _part(kitten, "Tail")
	if tail:
		tail.rotation = Vector3(0, 0, 0.35 * sin(_time * 4.0))


## Looks at the hero, waves while it waits and jumps for joy.
func _wait_there(who: Node3D, deed: HeroDeeds.Deed, at: Vector3) -> void:
	var joy := deed.state == "done"
	who.global_position = at + Vector3(0, absf(sin(_time * (8.0 if joy else 3.0))) * (0.5 if joy else 0.06), 0)
	who.rotation = Vector3(0, lerp_angle(who.rotation.y, _toward(at), 0.12), 0.05 * sin(_time * 3.0))
	for side: String in ["ArmL", "ArmR"]:
		var arm := _part(who, side)
		if arm:
			var s := -1.0 if side == "ArmL" else 1.0
			var near := game.body.at.distance_to(at) < 40.0
			arm.rotation.z = s * (1.9 + 0.45 * sin(_time * 11.0 + s)) if joy or (near and s > 0.0) else s * 0.15


## In the end they become small and are gone.
func _leave(deed: HeroDeeds.Deed, nodes: Array) -> void:
	if deed.state != "done":
		return
	var size := 1.0 - smoothstep(4.2, 4.8, deed.time)
	for node: Node3D in nodes:
		node.scale = Vector3.ONE * maxf(0.01, size)


func _show_rascal(who: HeroDeeds.Rascal, node: Node3D, delta: float) -> void:
	node.visible = who.state != "gone" and who.at.distance_squared_to(view.eye) < FAR * FAR
	if not node.visible:
		return
	var turn := who.turn
	var up := Vector3.ZERO
	var tilt := Basis.IDENTITY
	var arms := Vector2(0, 0)
	var size := 1.0
	var beat := who.time * (who.fast * 1.3)
	match who.state:
		"busy":
			match who.kind:
				"r_robot":
					tilt = Basis(Vector3.RIGHT, who.fast * 0.02) * Basis(Vector3.BACK, 0.10 * sin(who.time * 5.0))
					var wheel := _part(node, "Wheel")
					if wheel:
						wheel.rotate_x(who.fast * delta / 0.42)
					var head := _part(node, "Head")
					if head:
						head.rotation.y = 0.5 * sin(who.time * 2.0)
					arms = Vector2(0.5 * sin(who.time * 9.0), 0.5 * sin(who.time * 9.0 + 1.0))
				"r_gull":
					var flap := 0.55 * sin(who.time * 9.0)
					for side: String in ["FlapL", "FlapR"]:
						var wing := _part(node, side)
						if wing:
							wing.rotation.z = flap * (-1.0 if side == "FlapL" else 1.0)
					up.y = -0.25 * sin(who.time * 9.0)
					tilt = Basis(Vector3.BACK, -0.2 * who.sign_)
				"r_coon":
					var gun := _part(node, "Gun")
					var kick := maxf(0.0, who.throws - 1.45) * 2.0
					if gun:
						gun.position.z = -0.35 * kick
					var tail := _part(node, "Tail")
					if tail:
						tail.rotation.y = 0.4 * sin(who.time * 3.0)
					up.y = 0.05 * absf(sin(who.time * 5.0))
					tilt = Basis(Vector3.RIGHT, -0.25 * kick)
				_:
					up.y = absf(sin(beat * 0.5)) * 0.16 * clampf(who.fast / 4.0, 0.3, 1.0)
					tilt = Basis(Vector3.BACK, 0.13 * sin(beat * 0.5)) * Basis(Vector3.RIGHT, 0.018 * who.fast)
					arms = Vector2(0.35, 0.25) * sin(beat * 0.5)
			if who.safe > 0.0:  # without the shield: round and round
				turn += who.safe * 14.0
		"dizzy":
			turn += 9.0 * maxf(0.0, 1.2 - who.time)
			tilt = Basis(Vector3.BACK, 0.25 * sin(who.time * 6.0)) * Basis(Vector3.RIGHT, 0.18 * cos(who.time * 6.0))
		"bye":
			turn = lerp_angle(turn, _toward(who.at), smoothstep(0.0, 0.3, who.time))
			up.y = absf(sin(who.time * 8.0)) * 0.3
			arms = Vector2(0, 2.2 + 0.5 * sin(who.time * 14.0))
			size = 1.0 - smoothstep(1.2, 1.5, who.time)
	node.global_transform = Transform3D(Basis(Vector3.UP, turn) * tilt * Basis.from_scale(Vector3.ONE * maxf(0.01, size)), who.at + up)
	var left_ := _part(node, "ArmL")
	var right := _part(node, "ArmR")
	if left_:
		left_.rotation.x = arms.x
	if right:
		right.rotation = Vector3(-arms.y, 0, 0) if who.state == "busy" else Vector3(0, 0, arms.y * 0.5)
	var stars := node.get_node("Stars") as Node3D
	stars.visible = who.state == "dizzy"
	stars.position.y = 0.9 if who.kind == "r_gull" else 2.7 if who.kind != "r_bucket" else 3.5
	stars.rotation.y = _time * 7.0


## The rascal loses what it has taken; the bucket slips over the eyes.
func drop(who: HeroDeeds.Rascal) -> void:
	for deed in game.deeds.deeds:
		var k := deed.gang.find(who)
		if k < 0 or not _shown.has(deed.get_instance_id()):
			continue
		var loot := _part(_shown[deed.get_instance_id()].nodes[k], "Loot")
		if loot and loot.visible:
			var fly := loot.duplicate() as Node3D
			loot.hide()
			add_child(fly)
			fly.global_transform = loot.global_transform
			var to := fly.global_position + Vector3(randf_range(-3, 3), -1.2, randf_range(-3, 3))
			var tween := fly.create_tween().set_parallel()
			tween.tween_property(fly, "global_position:x", to.x, 0.9)
			tween.tween_property(fly, "global_position:z", to.z, 0.9)
			tween.tween_property(fly, "rotation", Vector3(5, 7, 3), 0.9)
			tween.tween_property(fly, "global_position:y", fly.global_position.y + 3.0, 0.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tween.tween_property(fly, "global_position:y", to.y, 0.5).set_delay(0.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tween.tween_property(fly, "scale", Vector3.ONE * 0.01, 0.25).set_delay(0.9)
			tween.chain().tween_callback(fly.queue_free)
		var hat := _part(_shown[deed.get_instance_id()].nodes[k], "Hat")
		if hat and who.state != "busy":
			hat.position.y -= 0.34


func _show_flames(delta: float) -> void:
	var n := 0
	_smoke -= delta
	var puffs := _smoke <= 0.0
	if puffs:
		_smoke = 0.22
	for deed in game.deeds.deeds:
		if deed.kind != "fire":
			continue
		var far := deed.at.distance_to(view.eye)
		for k in deed.flames.size():
			if deed.heat[k] <= 0.02 or n >= 24 or far > 420.0:
				continue
			var t := _time * 9.0 + k * 1.9
			var size := 1.35 * deed.heat[k] * (1.0 + 0.1 * sin(t))
			_flames.set_instance_transform(n, Transform3D(Basis(Vector3.UP, _time * 1.6 + k) * Basis(Vector3.BACK, 0.10 * sin(t * 0.7)) * Basis.from_scale(Vector3(size, size * (1.1 + 0.2 * sin(t * 1.3)), size)), deed.flames[k]))
			n += 1
			if puffs and deed.heat[k] >= 1.0 and k == int(_time * 4.5) % deed.flames.size() and far < 220.0:
				Puff.burst(view, deed.flames[k] + Vector3(0, 2.6, 0), 3, 14.0, 5.0, Color("#6b7280"), 0.5, 2.0, Vector3.UP, 1.0)
	_flames.visible_instance_count = n


func _show_bees() -> void:
	var n := 0
	for bee: HeroGame.Bee in game.bees.slice(0, 24):
		var way := bee.speed.normalized() if bee.speed.length() > 0.5 else Vector3.BACK
		var turned := Basis.looking_at(-way, Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT)
		var at := bee.at + Vector3(0, 0.2 * sin(_time * 17.0 + n * 2.0), 0)
		_bees.set_instance_transform(n, Transform3D(turned.scaled_local(Vector3.ONE * 1.15), at))
		_fans.set_instance_transform(n, Transform3D(turned.scaled_local(Vector3(1.15, 1.15 * (0.4 + 0.9 * absf(sin(_time * 50.0 + n))), 1.15)), at))
		n += 1
	_bees.visible_instance_count = n
	_fans.visible_instance_count = n


## Where somebody wants to go: a column of light and rings on the ground.
func _show_beam(delta: float) -> void:
	var deed := game.deeds.with_me
	_beam.visible = deed != null
	if deed == null:
		return
	_beam.global_position = deed.goal + Vector3(0, 15.0, 0)
	_rings -= delta
	if _rings <= 0.0 and deed.goal.distance_to(view.eye) < 120.0:
		_rings = 0.8
		view.wave(deed.goal + Vector3(0, 0.25, 0), Vector3.UP, LOVE, 5.0, 0.9)


func hearts(at: Vector3) -> void:
	for k in 9:
		heart(at)


func heart(at: Vector3) -> void:
	var one := Sprite3D.new()
	one.texture = load("res://assets/ui/hugs_heart.png")
	one.pixel_size = randf_range(0.5, 1.0) / maxf(1.0, one.texture.get_width())
	one.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	one.position = at + Vector3(randf_range(-1, 1), randf_range(0.3, 1.4), randf_range(-1, 1))
	add_child(one)
	var tween := one.create_tween().set_parallel()
	tween.tween_property(one, "position", one.position + Vector3(randf_range(-1.6, 1.6), randf_range(2.5, 4.5), randf_range(-1.6, 1.6)), 1.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(one, "modulate:a", 0.0, 0.5).set_delay(0.9)
	tween.chain().tween_callback(one.queue_free)
