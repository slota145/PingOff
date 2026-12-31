class_name HugsGiant
extends Node3D
## A giant who wants to hug the penguin: assets/models/hugs/giant_<id>.glb (tools/blender/hugs_giants.py) and everything it can do.
## The game moves and turns this node (the front is +z) and calls frame() every step; play() starts a move, "" ends it.

## A move has ended by itself.
signal done(what: String)

const FILE := "res://assets/models/hugs/giant_%s.glb"
const IDS: Array[String] = ["granny", "cook", "octopus", "dj", "bear", "cake"]
## How wide each one stands, for the rules.
const RADIUS: Dictionary[String, float] = {"granny": 1.45, "cook": 1.45, "octopus": 1.9, "dj": 1.45, "bear": 1.3, "cake": 1.75}
## When something happens in a move: the arms close, the thing leaves the hand, the ground shakes.
const MOMENT: Dictionary[String, float] = {"reach": 1.15, "throw": 0.55, "stomp": 0.9, "belly": 0.9}
## How long a move lasts ("dizzy" goes on until play("")).
const LONG: Dictionary[String, float] = {"reach": 1.9, "throw": 1.0, "stomp": 1.35, "belly": 1.5, "bye": 2.2}
const JUMP := 1.9

var id := ""
var tall := 4.5
## What it does now: "", or the name of the move, and since when.
var doing := ""
var time := 0.0
var _model: Node3D
var _parts: Dictionary[String, Node3D] = {}
var _rest: Dictionary[String, Vector3] = {}
## For arms and tentacles: which way they point.
var _way: Dictionary[String, Vector3] = {}
## yaw towards the front and height of an arm, as they are now.
var _pose: Dictionary[String, Vector2] = {}
var _look: ShaderMaterial
var _lean := Vector3.ZERO
var _nod := Vector3.ZERO
var _phase := 0.0
var _clock := 0.0
var _hit := 0.0


func build(which: String) -> void:
	id = which
	_model = (load(FILE % id) as PackedScene).instantiate()
	add_child(_model)
	KartWorld.painted(_model)
	var high := 0.0
	_look = ShaderMaterial.new()  # its own: a hit makes only this giant bright
	_look.shader = load("res://assets/shaders/hugs_giant.gdshader")
	for part: MeshInstance3D in _model.find_children("*", "MeshInstance3D", true, false):
		_parts[str(part.name)] = part
		_rest[str(part.name)] = part.position
		var box := part.get_aabb()
		var up := part.position.y
		var above := part.get_parent() as Node3D
		while above and above != _model:
			up += above.position.y
			above = above.get_parent() as Node3D
		high = maxf(high, up + box.end.y)
		if str(part.name).begins_with("Lamp"):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		for i in part.mesh.get_surface_count():
			part.set_surface_override_material(i, _look)
	tall = high
	for name_: String in _parts:
		if name_.begins_with("Arm") or (name_.begins_with("Leg") and name_.length() == 4 and name_[3].is_valid_int()):
			var middle := _parts[name_].transform.basis * (_parts[name_] as MeshInstance3D).get_aabb().get_center()
			_way[name_] = Vector3(middle.x, 0, middle.z).normalized() if id == "octopus" else Vector3(signf(middle.x), 0, 0)
			_pose[name_] = Vector2.ZERO


func radius() -> float:
	return RADIUS.get(id, 1.5)


func play(what: String) -> void:
	if what == "hit":
		_hit = 1.0
		return
	doing = what
	time = 0.0


## moving: 0 = stands, 1 = walks.
func frame(delta: float, moving: float) -> void:
	if not is_instance_valid(_model):
		return
	_clock += delta
	time += delta
	_phase = fmod(_phase + delta * 6.5 * moving, TAU)
	_hit = maxf(0.0, _hit - delta * 4.5)
	var swing := sin(_phase) * moving
	var breath := sin(_clock * 2.2)
	# what a walking or standing one does; moves below change it
	var lean := Vector3(0.04 * moving, 0, 0.10 * swing)
	var nod := Vector3(0.03 * breath - (0.08 if id in ["cake", "octopus"] else 0.20), 0, -0.08 * swing + 0.03 * sin(_clock * 1.3))
	var left := Vector2(0.15, 0.10 * breath + 0.16 * moving * sin(_phase * 2.0))
	var right := Vector2(0.15, 0.10 * breath - 0.16 * moving * sin(_phase * 2.0))
	var up := absf(sin(_phase)) * 0.22 * moving
	var squash := 0.012 * breath + 0.05 * moving * pow(1.0 - absf(sin(_phase)), 3.0)
	var forth := 0.0
	var quick := 9.0
	var wide := 1.0
	match doing:
		"reach":
			if time < 0.9:
				var k := smoothstep(0.0, 0.7, time)
				left = Vector2(-0.50, 0.55 + 0.05 * sin(time * 30.0)) * k
				right = left
				lean = Vector3(-0.20 * k, 0, 0.02 * sin(time * 26.0) * k)
				nod = Vector3(-0.10 * k, 0, 0)
				forth = -0.25 * k
				squash = -0.05 * k
			elif time < 1.5:
				left = Vector2(1.45, -0.18)
				right = left
				var k := smoothstep(0.9, 1.15, time)
				lean = Vector3(0.38 * k, 0, 0)
				nod = Vector3(-0.30, 0, 0)
				forth = 0.75 * k
				squash = 0.05 * k
				quick = 16.0
			else:
				forth = 0.75 * (1.0 - smoothstep(1.5, 1.9, time))
		"throw":
			if time < 0.5:
				right = Vector2(-0.65, 0.95)
				lean = Vector3(-0.12, 0, 0.12)
				quick = 11.0
			elif time < 0.75:
				right = Vector2(1.35, -0.05)
				lean = Vector3(0.22, 0, -0.06)
				quick = 24.0
		"stomp", "belly":
			var flat := doing == "belly"
			if time < 0.25:
				squash = 0.16 * sin(time / 0.25 * PI * 0.5)
				left = Vector2(-0.3, -0.5)
				right = left
			elif time < 0.9:
				var u := (time - 0.25) / 0.65
				up = 4.0 * JUMP * u * (1.0 - u)
				squash = 0.16 * (1.0 - minf(u * 8.0, 1.0)) - 0.07 * sin(u * PI)
				left = Vector2(-0.1, 0.95)
				right = left
				if flat:
					lean = Vector3(0.62 * smoothstep(0.2, 0.95, u), 0, 0)
					nod = Vector3(-0.35 * u, 0, 0)
				quick = 14.0
			else:
				var k := (time - 0.9) / (LONG[doing] - 0.9)
				up = 0.0
				squash = 0.26 * exp(-5.0 * k) * cos(k * 9.0)
				lean = Vector3((0.62 if flat else 0.0) * (1.0 - smoothstep(0.35, 1.0, k)), 0, 0)
				left = Vector2(0.0, -0.15)
				right = left
				quick = 20.0
		"dizzy":
			var a := time * 4.2
			lean = Vector3(0.13 * cos(a), 0, 0.15 * sin(a))
			nod = Vector3(0.24 * cos(a - 0.9), 0, 0.26 * sin(a - 0.9))
			left = Vector2(0.55, -0.45 + 0.12 * sin(a))
			right = Vector2(0.55, -0.45 - 0.12 * sin(a))
		"bye":
			if time < 1.2:
				up = absf(sin(time * TAU * 0.83)) * 0.35
				right = Vector2(0.1, 0.85 + 0.38 * sin(time * 16.0))
				left = Vector2(0.4, 0.35)
				nod = Vector3(-0.1, 0, 0.14 * sin(time * 8.0))
				quick = 16.0
			else:
				var u := clampf((time - 1.2) / 0.35, 0.0, 1.0)
				up = 4.0 * 0.9 * u * (1.0 - u)
				var k := smoothstep(1.55, 2.0, time)
				squash = 0.90 * k
				wide = 1.0 + 0.30 * k
				left = Vector2(0.3, 0.8 - 1.2 * k)
				right = left
				var gone := smoothstep(2.0, 2.2, time)
				squash = lerpf(squash, 0.98, gone)
				wide *= 1.0 - 0.98 * gone
	if _hit > 0.0:
		squash += 0.10 * sin(_hit * PI)
	var part := 1.0 - exp(-quick * delta)
	_lean = _lean.lerp(lean, part)
	_nod = _nod.lerp(nod, part)
	var high := maxf(1.0 - squash, 0.02)
	var side := wide * (1.0 + squash * 0.35) if doing != "bye" or time < 1.55 else wide
	_model.transform = Transform3D(Basis.from_euler(_lean) * Basis.from_scale(Vector3(side, high, side)), Vector3(0, up, forth))
	if _parts.has("Head"):
		_parts.Head.basis = Basis.from_euler(_nod)
	for name_: String in _way:
		var aim := left if name_ == "ArmL" else right
		if name_.begins_with("Leg"):  # tentacles row one after another
			var k := float(name_.substr(3).to_int())
			aim = Vector2(0.16 * sin(_phase + k * 1.7) * moving + 0.05 * sin(_clock * 1.7 + k), 0.10 * sin(_clock * 2.0 + k * 1.3) + 0.22 * moving * maxf(0.0, cos(_phase + k * 1.7)))
			if doing in ["reach", "belly", "stomp"] and time < 0.9:
				aim.y += 0.30
		elif id == "octopus":  # his arms point nearly to the front already
			aim.x *= 0.22
			aim.y = aim.y * 0.8 + (0.35 if doing == "reach" and time >= 0.9 else 0.0)
		_pose[name_] = _pose[name_].lerp(aim, part)
		var way := _way[name_]
		var turn := -_pose[name_].x if way.x > 0.0 else _pose[name_].x
		_parts[name_].basis = Basis(Vector3.UP, turn) * Basis(way.cross(Vector3.UP).normalized(), _pose[name_].y)
	for leg: String in ["LegL", "LegR"]:
		if _parts.has(leg):
			_parts[leg].basis = Basis(Vector3.RIGHT, (0.55 if leg == "LegL" else -0.55) * cos(_phase) * moving)
			_parts[leg].position = _rest[leg] + Vector3(0, maxf(0.0, swing * (1.0 if leg == "LegL" else -1.0)) * 0.12, 0)
	if _parts.has("LampA"):  # his chain of lights
		var beat := fmod(_clock, 0.8) < 0.4
		_parts.LampA.visible = beat or doing == "bye"
		_parts.LampB.visible = not beat
	_look.set_shader_parameter("flash", _hit)
	if doing == "bye" and time >= LONG.bye:
		visible = false
	if LONG.has(doing) and time >= LONG[doing]:
		var ended := doing
		doing = ""
		done.emit(ended)
