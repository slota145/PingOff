class_name HeroVillainView
extends Node3D
## Draws the great foes: the machine (villains/<id>.gd), the red marks in the street, and what flies there; and their noises.

const LAUGH: Dictionary[String, String] = {"mors": "foe_mors", "frost": "foe_baron", "gull": "foe_queen"}
const MARKS := 8
## The shader draws marks for a small snow fight; here everything is so many times bigger.
const THICK := 2.6

var game: HeroGame
var view: HeroView
var machine: VillainMachine
var _sheets: Array[MeshInstance3D] = []
var _flying: Dictionary = {}
var _ball: Mesh
var _time := 0.0


func build(view_: HeroView) -> void:
	view = view_
	game = view.game
	var sheet := PlaneMesh.new()
	sheet.size = Vector2(2, 2)
	for k in MARKS:
		var node := MeshInstance3D.new()
		node.mesh = sheet
		var look := ShaderMaterial.new()
		look.shader = preload("res://assets/shaders/battle_mark.gdshader")
		node.material_override = look
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.custom_aabb = AABB(Vector3(-1, -1, -1), Vector3(2, 2, 2))
		node.hide()
		add_child(node)
		_sheets.append(node)
	var ball := SphereMesh.new()
	ball.radius = 1.7
	ball.height = 3.4
	ball.radial_segments = 18
	ball.rings = 10
	var snow := StandardMaterial3D.new()
	snow.albedo_color = Color("#f4f9ff")
	ball.material = snow
	_ball = ball
	_listen()


func _listen() -> void:
	var foes := game.villains
	foes.came.connect(func(who: HeroVillains.Villain) -> void:
		if is_instance_valid(machine):
			machine.queue_free()
		machine = VillainMachine.of(who, view)
		add_child(machine)
		machine.build()
		machine.show_at(0.0))
	foes.arrived.connect(func(who: HeroVillains.Villain) -> void:
		if who.id == "gull":
			return
		Sounds.play(self, "robot_stomp", _near(-1.0, who.at), 0.7)
		Buzz.go(70)
		for k in 9:
			var a := TAU * k / 9.0
			view.heap(who.at + Vector3(sin(a), 0, cos(a)) * 7.0, 1.7, 2.0)
		view.puff(who.at + Vector3(0, 1, 0), 50, 22.0, Color.WHITE, 0.8, 1.1, 85.0)
		view.wave(who.at + Vector3(0, 0.6, 0), Vector3.UP, Color.WHITE, 26.0, 0.6))
	foes.trod.connect(func(at: Vector3) -> void:
		if at.distance_to(view.eye) < 130.0:
			Sounds.play(self, "mech_step", _near(-5.0, at), 0.85)
			view.puff(at, 12, 8.0, Color.WHITE, 0.45, 0.7, 85.0)
			view.wave(at + Vector3(0, 0.3, 0), Vector3.UP, Color.WHITE, 7.0, 0.4)
			if at.distance_to(game.body.at) < 40.0:
				Buzz.go(18))
	foes.hurt.connect(func(part: HeroVillains.Part, strong: float) -> void:
		machine.hurt(part.id, strong)
		Sounds.play(self, "foe_hit" if not part.id.begins_with("birds") and part.id != "balloon" else "hero_bonk", -4.0, randf_range(0.9, 1.15) * (1.0 if strong < 5.0 else 0.85))
		var at := _skin(part)
		view.puff(at, 16, 13.0, HeroView.GOLD, 0.26, 0.5, 180.0)
		view.puff(at, 10, 9.0, Color.WHITE, 0.4, 0.5, 180.0)
		view.wave(at, view.eye - at, Color("#fff3b0"), 3.5 + strong, 0.25)
		Buzz.go(25 if strong < 5.0 else 45))
	foes.clanged.connect(func(part: HeroVillains.Part) -> void:
		Sounds.play(self, "hero_bonk", -9.0, 1.5)
		view.puff(_skin(part), 8, 8.0, Color("#bfeaff"), 0.16, 0.4, 180.0))
	foes.broke.connect(func(part: HeroVillains.Part) -> void:
		machine.lose(part.id)
		machine.hurt(part.id, 9.0)
		Sounds.play(self, "foe_break", -1.0)
		Sounds.play(self, "hero_boom", -4.0)
		var at := part.at
		view.puff(at, 40, 20.0, HeroView.GOLD, 0.36, 0.9, 180.0)
		view.puff(at, 30, 13.0, Color(0.45, 0.47, 0.53), 1.0, 1.0, 180.0)
		for k in 2:
			view.wave(at, [view.eye - at, Vector3.UP][k], [Color("#fff3b0"), Color("#ffb35c")][k], 15.0, 0.45)
		Buzz.go(90))
	foes.began.connect(func(what: String) -> void:
		if what == "charge":
			Sounds.play(self, "robot_ram", -5.0, 0.8)
		if randf() < 0.6:
			_laughs())
	foes.tired.connect(func() -> void:
		if foes.now and foes.now.at.distance_to(view.eye) < 130.0:
			Sounds.play(self, "foe_tired", -9.0))
	foes.landed.connect(_on_landed)
	foes.left.connect(func(_who: HeroVillains.Villain) -> void:
		if is_instance_valid(machine):
			if is_instance_valid(machine.rider):
				view.puff(machine.rider.global_position, 24, 8.0, Color.WHITE, 0.6, 0.8, 180.0)
			machine.queue_free()
		machine = null)


## Quieter from far away.
func _near(loud: float, at: Vector3) -> float:
	return loud - clampf((at.distance_to(view.eye) - 40.0) * 0.14, 0.0, 22.0)


## Where one sees it being hit: on the side of the eye.
func _skin(part: HeroVillains.Part) -> Vector3:
	return part.at + (view.eye - part.at).normalized() * minf(part.size, 3.0)


func _laughs() -> void:
	if not is_instance_valid(machine) or machine.who.at.distance_to(view.eye) > 140.0:
		return
	machine.laugh()
	Sounds.play(self, LAUGH[machine.who.id], _near(-5.0, machine.who.at))


func _on_landed(mark: HeroVillains.Mark, on_hero: bool) -> void:
	if _flying.has(mark):
		(_flying[mark] as Node3D).queue_free()
		_flying.erase(mark)
	var at := mark.at + Vector3(0, 0.6, 0)
	match mark.kind:
		"punch":
			Sounds.play(self, "foe_punch", -2.0)
			_shake_ground(at, 1.5, 14.0)
		"stomp":
			Sounds.play(self, "robot_stomp", -1.0, 0.8)
			_shake_ground(at, 2.2, 24.0)
		"ball", "man":
			Sounds.play(self, "floe_splat_big", -5.0, randf_range(0.8, 1.0))
			view.puff(at, 26, 13.0, Color.WHITE, 0.55, 0.9, 80.0)
			view.wave(at, Vector3.UP, Color.WHITE, 8.0, 0.4)
		"fish":
			Sounds.play(self, "floe_splat", -5.0, randf_range(0.8, 1.1))
			view.puff(at, 16, 11.0, Color("#bfeaff"), 0.34, 0.8, 80.0)
			view.puff(at, 7, 9.0, Color("#6fa7cf"), 0.4, 0.8, 80.0)
			view.wave(at, Vector3.UP, Color("#bfeaff"), 7.0, 0.4)
	if on_hero:
		view.puff(view.actor.middle(), 18, 7.0, Color.WHITE, 0.24, 0.7, 180.0)
		Sounds.play(self, "snow_pop", -5.0)
		Sounds.play(self, "hero_up", -9.0, 0.8)
		Buzz.go(40)
		if is_instance_valid(machine):
			machine.laugh()


func _shake_ground(at: Vector3, big: float, wide: float) -> void:
	if at.y < 3.0:
		for k in 7:
			var a := TAU * k / 7.0 + randf()
			view.heap(at + Vector3(sin(a), -0.6, cos(a)) * 3.0 * big, 0.9 * big, 1.5)
	view.puff(at, 34, 17.0, Color.WHITE, 0.55, 0.9, 80.0)
	view.wave(at, Vector3.UP, Color("#ffb35c"), wide, 0.5)
	Buzz.go(60)


func show_at(delta: float) -> void:
	_time += delta
	if is_instance_valid(machine):
		machine.show_at(delta)
	var marks := game.villains.marks
	var n := 0
	for mark in marks:
		_fly(mark)
		if mark.kind == "man" or n >= MARKS:
			continue
		var node := _sheets[n]
		var look := node.material_override as ShaderMaterial
		node.visible = true
		node.position = mark.at + Vector3(0, 0.28 if mark.at.y > 0.5 else 0.42, 0)
		node.rotation.y = atan2(mark.way.x, mark.way.z) if mark.kind == "charge" else 0.0
		look.set_shader_parameter("shape", 2.0 if mark.kind == "charge" else 0.0)
		node.scale = Vector3.ONE * (mark.far * 1.05 if mark.kind == "charge" else mark.r * 1.1)
		look.set_shader_parameter("size", mark.r / THICK)
		look.set_shader_parameter("far", mark.far / THICK)
		look.set_shader_parameter("fill", mark.fill())
		look.set_shader_parameter("clock", _time)
		n += 1
	for k in range(n, MARKS):
		_sheets[k].visible = false
	for mark: HeroVillains.Mark in _flying.keys():
		if not mark in marks:
			(_flying[mark] as Node3D).queue_free()
			_flying.erase(mark)


## What is thrown flies in a bow to its mark.
func _fly(mark: HeroVillains.Mark) -> void:
	if not mark.kind in ["ball", "man", "fish"] or mark.time < mark.start:
		return
	if not _flying.has(mark):
		var node: Node3D
		if mark.kind == "ball":
			var one := MeshInstance3D.new()
			one.mesh = _ball
			node = one
		else:
			node = CityKit.make("foe_fish" if mark.kind == "fish" else "snowman")
			node.scale = Vector3.ONE * (2.4 if mark.kind == "fish" else 1.0)
		add_child(node)
		_flying[mark] = node
		if mark.kind != "fish":
			Sounds.play(self, "foe_thoomp", -5.0, randf_range(0.9, 1.1))
			view.puff(mark.from, 14, 12.0, Color.WHITE, 0.6, 0.6, 60.0, mark.at - mark.from)
			if is_instance_valid(machine) and machine.has_method("shoot"):
				machine.call("shoot")
	var t := clampf((mark.time - mark.start) / (mark.long - mark.start), 0.0, 1.0)
	var node: Node3D = _flying[mark]
	node.position = mark.from.lerp(mark.at + Vector3(0, 1.0, 0), t if mark.kind != "fish" else t * t) + Vector3(0, 0.0 if mark.kind == "fish" else 15.0 * sin(PI * t), 0)
	node.rotation = Vector3(0.0 if mark.kind == "fish" else t * 9.0, t * 6.0, 0.2 * sin(t * 20.0))
