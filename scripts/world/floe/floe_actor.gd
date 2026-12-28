class_name FloeActor
extends Node3D
## The picture of one penguin of the round: the penguin, its launcher, what it glides with, bubble, ice cube, balloon and shadow.

## Farther than this nobody is drawn (the fog and the sea hide it anyway).
const FAR := 95.0

## Launchers that take the look from the snowy trail; the really silly ones (fish, melon, dryer, rod, cat fish) keep their own.
const DRESSED: Array[String] = ["hand", "sling", "crank", "trumpet", "straw"]

var who: FloeFighter
## How the launcher looks (gun_<id>) or "".
var outfit := ""
## The podium under the winner.
var podium := 0.0
var _shout: MeshInstance3D
var penguin: Penguin
var near := 0.0
var _gun: MeshInstance3D
var _gun_kind := ""
var _glider: FloeGlider
var _show: Tween
var _bubble: MeshInstance3D
var _cube: MeshInstance3D
var _shadow: MeshInstance3D
var _balloon: MeshInstance3D
var _bump := 0.0
var _kick := 0.0
var _strong := 0.5
var _jumps := 0
var _time := 0.0
var _size := 1.0
var _state := ""
var _tilt := 0.0
## Leaning into a turn, pushed away by a hit, pressed together by a landing (a spring: how much, how fast).
var _lean := 0.0
var _yaw := 0.0
var _shove := Vector3.ZERO
var _press := Vector2.ZERO
## Snow that sticks to it: 0..1, and its material.
var _coat := 0.0
var _snow: ShaderMaterial
## The fresh ice cube jumps: seconds of it, and what happens when it is down again.
var _toss := 99.0
var _roll: Tween
var tossed := Callable()
## Blue for friends, red for foes (FloeGlow), transparent: none.
var shine := Color.TRANSPARENT
## In the small arenas: the colour of the team.
var _ring: MeshInstance3D


## team: blue or orange (headband, ring, a snowman in place of the ice cube); transparent on the big island.
func set_up(fighter: FloeFighter, team := Color.TRANSPARENT) -> void:
	who = fighter
	penguin = Slide._penguin(who.species)
	penguin.adaptive = true  # a light twin farther from the camera
	add_child(penguin)
	_size = float(Penguin.SHAPES[who.species]["head_z"]) / 1.2
	_gun = _part(null)
	take_glider(Catalog.GLIDERS.keys()[(who.index * 7 + 3) % Catalog.GLIDERS.size()])
	_bubble = _part(FloeKit.bubble(who.human))
	_cube = _part(FloeKit.cube())
	_balloon = _part(FloeKit.mesh("balloons"))
	_shadow = _part(SlideTrack._shadow_mesh(0.62))
	_shadow.top_level = true
	_shadow.show()
	if team.a > 0.0:
		_ring = _part(FloeTeam.ring(team))
		_ring.top_level = true
		_cube.mesh = FloeTeam.snowman()
		FloeTeam.band(penguin, team)
	_bubble.position.y = 0.6
	_cube.position.y = 0.70 if not _ring else 0.0


func glow(color: Color) -> void:
	shine = color
	_dress(false)


## The coloured edge, and over it the snow.
func _dress(snowy: bool) -> void:
	var edge: Material = FloeGlow.edge(shine) if shine.a > 0.0 and not (who.state == "down" and shine == FloeGlow.FOE) else null
	if not snowy:
		penguin.overlay(edge)
		return
	if not _snow:
		_snow = ShaderMaterial.new()
		_snow.shader = load("res://assets/shaders/floe_snow.gdshader")
	_snow.next_pass = edge
	penguin.overlay(_snow)


func _snow_on(delta: float) -> void:
	var goal := 0.0
	if who.state == "down":
		goal = 1.0
	elif who.state == "play":
		goal = clampf(1.0 - who.life / maxf(1.0, who.most), 0.0, 1.0)
	var was := _coat
	_coat = goal if near > 45.0 else move_toward(_coat, goal, delta * (5.0 if goal > _coat else 0.9))
	if (_coat > 0.03) != (was > 0.03):
		_dress(_coat > 0.03)
	if _coat > 0.03 and _coat != was:
		_snow.set_shader_parameter("much", _coat)


## For the shine behind the body: its middle, half of its long axis and its half width.
func middle() -> Vector3:
	return who.at + Vector3(0, (0.35 if who.belly else 0.78) * _size, 0)


func axis() -> Vector3:
	return Vector3(sin(who.yaw), 0, cos(who.yaw)) * 0.55 * _size if who.belly else Vector3(0, 0.42 * _size, 0)


func wide() -> float:
	return 0.52 * _size


## Everybody has some glider; the player chooses.
func take_glider(id: String) -> void:
	if _glider:
		_glider.queue_free()
	_glider = FloeGlider.make(id)
	_glider.position.y = 0.9 * _size
	_glider.hide()
	add_child(_glider)


func glider_sound() -> String:
	return _glider.sound()


## Holds the launcher in its new look while one chooses.
func show_outfit(id: String, pop := true) -> void:
	outfit = id
	_gun.visible = id != ""
	_gun_kind = id
	penguin.carry = 1.0 if id else 0.0
	if id:
		_gun.mesh = FloeKit.mesh(id)
		_gun.position = Vector3(-0.46, 0.80, 0.30) * _size
		if pop:
			_pop(_gun)


## A bubble with a picture over the head for a moment.
func shout(id: String) -> void:
	if is_instance_valid(_shout):
		_shout.queue_free()
	_shout = MeshInstance3D.new()
	var paper := QuadMesh.new()
	paper.size = Vector2.ONE * 1.15
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_texture = load("res://assets/ui/%s.png" % id)
	paper.material = look
	_shout.mesh = paper
	_shout.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shout.top_level = true
	add_child(_shout)
	_shout.scale = Vector3.ONE * 0.1
	var life := _shout.create_tween()
	life.tween_property(_shout, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	life.tween_interval(1.7)
	life.tween_property(_shout, "scale", Vector3.ONE * 0.05, 0.15)
	life.tween_callback(_shout.queue_free)
	_place_shout()


## Over the head, towards the camera and never small.
func _place_shout() -> void:
	if not is_instance_valid(_shout) or not is_inside_tree():
		return
	var camera := get_viewport().get_camera_3d()
	if not camera:
		return
	var at := global_position + Vector3(0, 2.05 * _size, 0)
	var big := _shout.scale.x
	var face := camera.global_basis.orthonormalized()
	var far := 1.0 + maxf(0.0, camera.global_position.distance_to(at) - 6.0) / 12.0
	at += face.y * 0.25 * (far - 1.0)
	_shout.global_transform = Transform3D(face.scaled_local(Vector3.ONE * maxf(big, 0.01)), at)
	(_shout.mesh as QuadMesh).size = Vector2.ONE * 1.15 * far


## On the screen before the round: up with what has just been chosen, and gently down again.
func show_glider(ground: float) -> void:
	stop_show()
	_glider.show()
	_pop(_glider)
	penguin.stance = "stand"
	penguin.eyes = "happy"
	var fly := create_tween()
	_show = fly
	fly.tween_method(func(t: float) -> void:
		position.y = ground + 0.7 * sin(minf(t * 1.6, 1.0) * PI / 2.0) * (1.0 - smoothstep(0.62, 1.0, t))
		rotation.y = smoothstep(0.18, 0.72, t) * TAU  # all around
		penguin.wings = 0.85 * (1.0 - smoothstep(0.9, 1.0, t)), 0.0, 1.0, 3.2)
	fly.tween_callback(func() -> void:
		_glider.hide()
		_show = null
		penguin.eyes = "open")


func shows() -> bool:
	return _show != null


func stop_show() -> void:
	if _show:
		_show.kill()
		_show = null
		_glider.hide()
		penguin.eyes = "open"
		penguin.wings = 0.0


## Only while nothing runs: pose() does it in the round.
func fly_shown(delta: float) -> void:
	_place_shout()
	if _glider.visible:
		_glider.fly(delta, get_parent(), true)


func _part(mesh: Mesh) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.hide()
	add_child(node)
	return node


func body_shown(on: bool) -> void:
	penguin.visible = on
	if not on:
		_gun.hide()
		_bubble.hide()


## way = where the snowball flew, strong = 0..1.
func hit(way := Vector3.ZERO, strong := 0.4) -> void:
	_bump = 1.0
	way.y = 0.0
	_shove = way.normalized() * lerpf(0.15, 0.55, strong) if way.length() > 0.01 else Vector3.ZERO


func kick(strong := 0.5) -> void:
	_kick = 1.0
	_strong = strong


## The launcher is full again.
func pop_gun() -> void:
	if _gun.visible:
		_gun.scale = Vector3.ONE * 0.6
		_gun.create_tween().tween_property(_gun, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## Lands on its feet: pressed together, and up again.
func land(hard: float) -> void:
	_press.y = -minf(hard, 12.0) * 0.42


## A new ice cube is thrown up and comes down again.
func toss() -> void:
	_toss = 0.0


## Knocked over: once around its own middle, a hard landing, and a little dizzy.
func somersault() -> void:
	if _roll:
		_roll.kill()
	_roll = create_tween()
	var middle := Vector3(0, 0.65 * _size, 0)
	_roll.tween_method(func(t: float) -> void:
		var turn := Basis(Vector3.RIGHT, t * TAU)
		penguin.transform = Transform3D(turn, middle - turn * middle), 0.0, 1.0, 0.72)
	_roll.tween_callback(land.bind(11.0))
	_roll.tween_method(func(t: float) -> void: penguin.rotation.z = 0.28 * sin(t * 15.0) * (1.0 - t), 0.0, 1.0, 0.75)


func pose(delta: float, eye: Vector3, land: FloeLand) -> void:
	_time += delta
	near = who.at.distance_to(eye)
	visible = who.state != "fly" and who.state != "out" and near < FAR
	if who.state == "fall" and near < 5.0 and not who.human:  # flies right in front of the camera: one could not see where to land
		visible = false
	_shadow.visible = visible and near < 40.0
	if _ring:
		_ring.visible = visible and near < 60.0 and who.state == "play"
	penguin.unseen = not visible
	if not visible:
		penguin.process_mode = Node.PROCESS_MODE_DISABLED if who.state == "out" or who.state == "fly" else Node.PROCESS_MODE_INHERIT
		return
	penguin.process_mode = Node.PROCESS_MODE_INHERIT
	penguin.visible = true
	position = who.at + Vector3(0, podium, 0)
	rotation.y = who.yaw
	_place_shout()
	_bump = maxf(0.0, _bump - delta * 4.0)
	_kick = maxf(0.0, _kick - delta * 7.0)
	if who.state != _state:
		_state = who.state
		_glider.visible = false
		_cube.visible = who.state == "down"
		if who.state == "down":
			_pop(_cube)
		_dress(_coat > 0.03)
		if who.state == "down":
			penguin.trick("flap")
	if who.glides and not _glider.visible:
		_glider.show()
		_pop(_glider)
	elif not who.glides:
		_glider.hide()
	if _glider.visible:
		_glider.fly(delta, get_parent(), near < 16.0 and near > 5.0)
	var flat := Vector2(who.move.x, who.move.z).length()
	penguin.stance = "sit" if who.sledge >= 0 else "belly" if who.belly or who.state == "fall" and not who.glides else "swim" if who.swims and who.sledge < 0 else "stand"
	penguin.walked = who.walked
	var spun := angle_difference(_yaw, who.yaw) / maxf(delta, 0.001)
	_yaw = who.yaw
	_lean = lerpf(_lean, clampf(-spun * 0.055, -0.30, 0.30) * clampf(flat / 5.0, 0.0, 1.5) if who.floor and who.state == "play" and who.sledge < 0 and not who.fire else 0.0, 1.0 - exp(-9.0 * delta))
	_shove *= exp(-9.0 * delta)
	_press.y += (-_press.x * 300.0 - _press.y * 15.0) * delta
	_press.x = clampf(_press.x + _press.y * delta, -0.35, 0.25)
	if _toss < 0.6:
		_toss += delta
		position.y += 1.5 * sin(minf(_toss / 0.6, 1.0) * PI)
		rotation.y += smoothstep(0.0, 0.6, _toss) * TAU
		if _toss >= 0.6:
			_press.y = -3.0
			if tossed.is_valid():
				tossed.call()
	position += _shove
	_snow_on(delta)
	penguin.waddle = clampf(flat / 2.5, 0.0, 1.0) if who.floor and not who.belly and who.state == "play" and who.sledge < 0 else 0.0
	if who.jumps != _jumps:
		_jumps = who.jumps
		_press.y = 2.4
		if who.move.y > 11.0:
			create_tween().tween_method(func(t: float) -> void: penguin.rotation.x = t * TAU, 0.0, 1.0, 0.9)
	var armed := who.tumble <= 0.0 and (who.bag.size() > 0 and who.hand >= 0 or outfit != "") and podium == 0.0 and who.state == "play" and not who.belly and (not who.swims or who.sledge >= 0)
	penguin.wings = lerpf(penguin.wings, 0.85 if not who.floor and who.sledge < 0 or who.state == "fall" else 0.0, 1.0 - exp(-9.0 * delta))
	penguin.carry = lerpf(penguin.carry, 1.0 if armed else 0.0, 1.0 - exp(-9.0 * delta))
	penguin.eyes = "sleep" if who.tumble > 0.0 else "happy" if who.state == "fall" or who.belly else "open"
	var slope := land.slope(who.ground_at())
	var ahead := Vector2(sin(who.yaw), cos(who.yaw))
	_tilt = lerpf(_tilt, -atan(slope.dot(ahead)) if who.belly else 0.0, 1.0 - exp(-10.0 * delta))
	var turned := Basis(Vector3.UP, rotation.y)
	var pushed := turned.inverse() * _shove  # as the penguin sees it
	rotation.x = _tilt + _bump * 0.12 * sin(_time * 30.0) + (0.13 * who.pace if penguin.stance == "stand" else 0.0) - 0.30 * _kick * _strong + pushed.z * 0.9
	rotation.z = _lean - pushed.x * 0.9
	scale = Vector3(1.0 - 0.5 * _press.x, 1.0 + _press.x, 1.0 - 0.5 * _press.x) * (1.0 + 0.08 * _bump)
	_gun.visible = armed
	if armed:
		var kind := outfit if outfit and who.launcher() in DRESSED else who.launcher()
		if _gun_kind != kind:
			_gun_kind = kind
			_gun.mesh = FloeKit.mesh(_gun_kind)
			_pop(_gun)
		_gun.position = Vector3(-0.46, 0.80, 0.30) * _size - Vector3(0, 0, 0.30 * _kick * _strong)  # beside the body: seen from behind
		_gun.rotation.x = (-asin(clampf(who.aim.y, -0.7, 0.7)) if who.fire else 0.0) - 0.55 * _kick * _strong
		_gun.scale = Vector3(1.0 + 0.22 * _kick * _strong, 1.0 + 0.22 * _kick * _strong, 1.0 - 0.28 * _kick * _strong) if _kick > 0.02 else _gun.scale if _gun.scale.x < 0.99 else Vector3.ONE
	_bubble.visible = (who.shield > 1.0 or who.safe > 0.0) and who.state == "play"
	if _bubble.visible:
		_bubble.scale = Vector3.ONE * (0.93 + 0.07 * maxf(who.shield / 100.0, minf(who.safe, 1.0)) + 0.02 * sin(_time * 3.0))
	if _shadow.visible:
		var high := land.ground(who.ground_at(), who.at.y)
		_shadow.global_transform = Transform3D(Basis(Vector3(1, slope.x, 0).normalized(), Vector3.UP, Vector3(0, slope.y, 1).normalized()), Vector3(who.at.x, maxf(high, 0.0) + 0.05, who.at.z))
		if _ring:
			_ring.global_transform = _shadow.global_transform.translated(Vector3(0, 0.03, 0))


func _pop(what: Node3D) -> void:
	what.scale = Vector3.ONE * 0.2
	what.create_tween().tween_property(what, "scale", Vector3.ONE * (_size if what == _cube and _ring else 1.0), 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## The ice cube flies away on balloons.
func fly_away(to: Node3D) -> void:
	var node := Node3D.new()
	to.add_child(node)
	node.global_position = who.at
	node.rotation.y = who.yaw
	for one: Array in [[FloeKit.cube(), 0.70], [FloeKit.mesh("balloons"), 1.45]]:
		var part := MeshInstance3D.new()
		part.mesh = one[0]
		part.position.y = one[1]
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(part)
	penguin.overlay(null)
	remove_child(penguin)
	node.add_child(penguin)
	penguin.process_mode = Node.PROCESS_MODE_INHERIT
	penguin.unseen = false
	penguin.stance = "stand"
	penguin.trick("wave")
	var up := node.create_tween()
	up.tween_property(node, "position:y", who.at.y + 32.0, 6.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	up.parallel().tween_property(node, "rotation:y", who.yaw + 7.0, 6.0)
	up.tween_callback(node.hide)
