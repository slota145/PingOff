class_name SiteToysView
extends Node3D
## Draws the things the player has put on the building site (SiteToys), sparks on their fuses, the smoke of a rocket, and the one that waits to be put.

var rules: SiteToys
var crumbs: SiteBlocksView
var _models: Dictionary[int, Node3D] = {}
var _time := 0.0
var _spark := 0.0
## What waits to be put: its picture in the world and a ring under it.
var _ghost: Node3D
var _ghost_kind := ""
var _ring: MeshInstance3D
var _ring_look: StandardMaterial3D


func build(rules_: SiteToys, crumbs_: SiteBlocksView) -> void:
	rules = rules_
	crumbs = crumbs_
	for toy in rules.all:
		_show(toy)
	rules.added.connect(func(toy: SiteToys.Toy) -> void:
		var one := _show(toy)
		one.scale = Vector3(1.25, 0.2, 1.25)
		one.create_tween().tween_property(one, "scale", Vector3.ONE, 0.55).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT))
	rules.removed.connect(func(toy: SiteToys.Toy) -> void:
		if _models.has(toy.number):
			_models[toy.number].queue_free()
			_models.erase(toy.number))
	var ring := TorusMesh.new()
	ring.inner_radius = 0.90
	ring.outer_radius = 1.0
	ring.rings = 36
	ring.ring_segments = 6
	_ring_look = StandardMaterial3D.new()
	_ring_look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring.material = _ring_look
	_ring = MeshInstance3D.new()
	_ring.mesh = ring
	_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ring.hide()
	add_child(_ring)


func _show(toy: SiteToys.Toy) -> Node3D:
	var one := SiteModel.make(SiteToys.model_of(toy.kind))
	add_child(one)
	_models[toy.number] = one
	_place(toy, one)
	return one


## The thing that will be put when the button is pressed; kind "" = none.
func ghost(kind: String, at: Vector2, yaw: float, good: bool) -> void:
	if kind != _ghost_kind:
		_ghost_kind = kind
		if is_instance_valid(_ghost):
			_ghost.queue_free()
		_ghost = null
		if kind != "":
			_ghost = SiteModel.make(SiteToys.model_of(kind) if SiteToys.KINDS.has(kind) else kind)
			for part: MeshInstance3D in _ghost.find_children("*", "MeshInstance3D"):
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(_ghost)
	_ring.visible = kind != ""
	if kind == "":
		return
	var high := rules.ground.height(at)
	_ghost.position = Vector3(at.x, high + (SiteToys.RADIUS if kind == "ball" else 0.0) + 0.25 + 0.15 * sin(_time * 5.0), at.y)
	_ghost.rotation.y = yaw
	_ghost.scale = Vector3.ONE * (0.86 + 0.05 * sin(_time * 5.0))
	_ghost.visible = good
	_ring.position = Vector3(at.x, high + 0.12, at.y)
	_ring.scale = Vector3.ONE * ((float(SiteToys.KINDS[kind].far) if SiteToys.KINDS.has(kind) else 4.3) + 0.35 + 0.06 * sin(_time * 5.0))
	_ring_look.albedo_color = Color("#4fe06a") if good else Color("#ff5a4a")


func _place(toy: SiteToys.Toy, one: Node3D) -> void:
	if toy.loose or toy.held:
		one.position = toy.air + (Vector3(0, SiteToys.RADIUS, 0) if toy.kind == "ball" else Vector3.ZERO)
		one.basis = toy.spin * Basis(Vector3.UP, toy.yaw)
		return
	one.position = toy.place()
	match toy.kind:
		"ball":
			one.position.y += SiteToys.RADIUS
			one.basis = toy.spin
		"domino":  # it turns over its lower edge
			var way := signf(toy.lean)
			var turn := Basis(Vector3.UP, toy.yaw)
			var edge := Vector3(0, 0, 0.25 * way)
			var lean := Basis(Vector3.RIGHT, toy.lean)
			one.basis = turn * lean
			one.position += turn * (edge - lean * edge)
		_:
			one.rotation = Vector3(0, toy.yaw, 0)


func frame(delta: float) -> void:
	_time += delta
	_spark -= delta
	var sparks := _spark <= 0.0
	if sparks:
		_spark = 0.05
	for toy in rules.all:
		if not _models.has(toy.number):
			continue
		var one := _models[toy.number]
		if one.scale.is_equal_approx(Vector3.ONE) or toy.loose or toy.held or toy.kind in ["ball", "domino", "duck", "pump"]:
			_place(toy, one)
		else:
			one.position = toy.place() + (Vector3(0, SiteToys.RADIUS, 0) if toy.kind == "ball" else Vector3.ZERO)
		if toy.kind in SiteToys.GROWS and toy.age > 0.6 and not toy.loose:
			toy.down = 1.0 if toy.wet else maxf(0.0, toy.down - delta * 2.0)
			toy.wet = false
			var wobble := 0.07 * sin(_time * 16.0) * toy.down
			one.scale = (1.0 + 0.7 * toy.grown) * Vector3(1.0 - wobble, 1.0 + wobble, 1.0 - wobble)
			if toy.held:
				one.position = toy.air
		match toy.kind:
			"fire":
				var burns := 1.0 if toy.down <= 0.0 else clampf(1.0 - toy.down * 12.0, 0.0, 1.0)
				for k in 3:
					var flame := one.find_child("Flame%d" % k, true, false) as Node3D
					if flame:
						flame.visible = burns > 0.0
						flame.scale = Vector3(1.0 + 0.10 * sin(_time * 9.0 + k * 2.0), 1.0 + 0.20 * sin(_time * 12.0 + k * 1.7), 1.0) * maxf(burns, 0.05)
						flame.rotation.y = 0.5 * sin(_time * 3.0 + k)
				if sparks and randf() < 0.25:
					crumbs.dust(toy.place() + Vector3(0, 1.9 if burns > 0.0 else 0.7, 0), 1, 0.55, Color("#d5dbe2") if burns <= 0.0 else Color("#fff0d8"), 0.2)
			"pump":
				var handle := one.find_child("Handle", true, false) as Node3D
				if handle:
					handle.rotation.z = 0.32 * sin(_time * 7.0) - 0.1 if toy.flows else lerpf(handle.rotation.z, 0.0, 0.1)
			"duck":
				one.rotation.z = 0.09 * sin(_time * 1.9 + toy.number)
				one.rotation.x = 0.06 * sin(_time * 1.5 + toy.number)
			"jump":
				for k in 2:
					var flag := one.find_child("SwayFlag%d" % k, true, false) as Node3D
					if flag:
						flag.rotation.y = 0.35 * sin(_time * 3.4 + k)
			"flag":
				var cloth := one.find_child("SwayFlag", true, false) as Node3D
				if cloth:
					cloth.rotation.y = 0.30 * sin(_time * 2.8 + toy.number)
			"trampoline":
				var net := one.find_child("Net", true, false) as Node3D
				if net:
					net.position.y = 0.55 - 0.35 * toy.down * absf(cos(toy.down * 9.0))
			"button":
				var cap := one.find_child("Button", true, false) as Node3D
				if cap:
					cap.position.y = 0.40 - 0.24 * minf(toy.down * 4.0, 1.0)
			"cushion":
				one.scale = Vector3(1.0 + 0.08 * toy.down, 1.0 - 0.45 * toy.down, 1.0 + 0.08 * toy.down) if toy.down > 0.0 else Vector3.ONE
			"rocket":
				if toy.flies:
					var part := one.find_child("Rocket", true, false) as Node3D
					if part:
						part.global_position = toy.air
						part.rotation.x = minf(0.35, toy.age * 0.5)
					if sparks:
						var back := Vector3(-sin(toy.yaw), 0, -cos(toy.yaw))
						crumbs.dust(toy.air + back * 1.3, 1, 0.9, Color("#fff4e2"), 0.3)
						crumbs.crumbs(toy.air + back * 1.2, 3, Color("#ffb02e"), 3.0, back * 5.0)
		if toy.fuse < INF and not toy.flies:
			one.scale = Vector3.ONE * (1.0 + 0.08 * absf(sin(_time * 24.0)))
			if sparks:
				crumbs.crumbs(toy.place() + Vector3(0, 1.9 if toy.kind == "barrel" else 1.5, 0) if not toy.held else toy.air + Vector3(0, 1.0, 0), 1, Color("#ffd23f"), 3.0)


func squeeze(toy: SiteToys.Toy) -> void:
	if not _models.has(toy.number):
		return
	var one := _models[toy.number]
	var tween := one.create_tween()
	tween.tween_property(one, "scale", Vector3(1.22, 0.72, 1.22), 0.08)
	tween.tween_property(one, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
