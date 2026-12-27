class_name FloeActor
extends Node3D
## The picture of one penguin of the round: the penguin, its launcher, what it glides with, bubble, ice cube, balloon and shadow.

const GLIDERS: Array[String] = ["umbrella", "balloons", "paper_wings"]
## Farther than this nobody is drawn (the fog and the sea hide it anyway).
const FAR := 95.0

var who: FloeFighter
var penguin: Penguin
var near := 0.0
var _gun: MeshInstance3D
var _gun_kind := ""
var _glider: MeshInstance3D
var _bubble: MeshInstance3D
var _cube: MeshInstance3D
var _shadow: MeshInstance3D
var _balloon: MeshInstance3D
var _bump := 0.0
var _kick := 0.0
var _jumps := 0
var _time := 0.0
var _size := 1.0
var _state := ""
var _tilt := 0.0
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
	_glider = _part(FloeKit.mesh(GLIDERS[who.index % GLIDERS.size()]))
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
	_glider.position.y = 0.9 * _size
	_bubble.position.y = 0.6
	_cube.position.y = 0.70 if not _ring else 0.0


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


func hit() -> void:
	_bump = 1.0


func kick() -> void:
	_kick = 1.0


func pose(delta: float, eye: Vector3, land: FloeLand) -> void:
	_time += delta
	near = who.at.distance_to(eye)
	visible = who.state != "fly" and who.state != "out" and near < FAR
	_shadow.visible = visible and near < 40.0
	if _ring:
		_ring.visible = visible and near < 60.0 and who.state == "play"
	penguin.unseen = not visible
	if not visible:
		penguin.process_mode = Node.PROCESS_MODE_DISABLED if who.state == "out" or who.state == "fly" else Node.PROCESS_MODE_INHERIT
		return
	penguin.process_mode = Node.PROCESS_MODE_INHERIT
	penguin.visible = true
	position = who.at
	rotation.y = who.yaw
	_bump = maxf(0.0, _bump - delta * 4.0)
	_kick = maxf(0.0, _kick - delta * 7.0)
	if who.state != _state:
		_state = who.state
		_glider.visible = false
		_cube.visible = who.state == "down"
		if who.state == "down":
			_pop(_cube)
			penguin.trick("flap")
	if who.glides and not _glider.visible:
		_glider.show()
		_pop(_glider)
	elif not who.glides:
		_glider.hide()
	var flat := Vector2(who.move.x, who.move.z).length()
	penguin.stance = "belly" if who.belly or who.state == "fall" and not who.glides else "swim" if who.swims else "stand"
	penguin.walked = who.walked
	penguin.waddle = clampf(flat / 2.5, 0.0, 1.0) if who.floor and not who.belly and who.state == "play" else 0.0
	if who.jumps != _jumps:
		_jumps = who.jumps
		if who.move.y > 11.0:
			create_tween().tween_method(func(t: float) -> void: penguin.rotation.x = t * TAU, 0.0, 1.0, 0.9)
	var armed := who.bag.size() > 0 and who.hand >= 0 and who.state == "play" and not who.belly and not who.swims
	penguin.wings = lerpf(penguin.wings, 0.85 if not who.floor or who.state == "fall" else 0.0, 1.0 - exp(-9.0 * delta))
	penguin.carry = lerpf(penguin.carry, 1.0 if armed else 0.0, 1.0 - exp(-9.0 * delta))
	penguin.eyes = "happy" if who.state == "fall" or who.belly else "open"
	var slope := land.slope(who.ground_at())
	var ahead := Vector2(sin(who.yaw), cos(who.yaw))
	_tilt = lerpf(_tilt, -atan(slope.dot(ahead)) if who.belly else 0.0, 1.0 - exp(-10.0 * delta))
	rotation.x = _tilt + _bump * 0.22 * sin(_time * 30.0)
	scale = Vector3.ONE * (1.0 + 0.08 * _bump)
	_gun.visible = armed
	if armed:
		if _gun_kind != who.launcher():
			_gun_kind = who.launcher()
			_gun.mesh = FloeKit.mesh(_gun_kind)
			_pop(_gun)
		_gun.position = Vector3(-0.46, 0.80, 0.30) * _size - Vector3(0, 0, 0.16 * _kick)  # beside the body: seen from behind
		_gun.rotation.x = (-asin(clampf(who.aim.y, -0.7, 0.7)) if who.fire else 0.0) - 0.25 * _kick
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
