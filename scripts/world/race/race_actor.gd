class_name RaceActor
extends Node3D
## The picture of one racer: the penguin on its belly, what it has on (bubble, rocket, wings, cloud), snow behind it and its shadow.

const HEART := 0.45

var who: Racer
var penguin: Penguin
var track: RaceTrack
var _bubble: MeshInstance3D
var _rocket: MeshInstance3D
var _wings: Array[MeshInstance3D] = []
var _cloud: MeshInstance3D
var _magnet: MeshInstance3D
var _flames: CPUParticles3D
var _spray: CPUParticles3D
var _shadow: MeshInstance3D
var _yaw := PI
var _tilt := 0.0
var _roll := 0.0
var _jumps := 0
var _spin := 0.0
var _time := 0.0
## Standing on the start or on the podium: not on the belly.
var stand := false
## Before the start they look at the player.
var shy := false


func set_up(racer: Racer, way: RaceTrack) -> void:
	who = racer
	track = way
	penguin = Slide._penguin(racer.species)
	penguin.position.y = -HEART
	add_child(penguin)
	_bubble = MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 0.95
	ball.height = 1.9
	ball.radial_segments = 24
	ball.rings = 12
	var soap := StandardMaterial3D.new()
	soap.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	soap.albedo_color = Color(0.45, 0.88, 1.0, 0.26)
	soap.roughness = 0.05
	soap.rim_enabled = true
	soap.rim = 1.0
	soap.rim_tint = 0.2
	ball.material = soap
	_bubble.mesh = ball
	_bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_bubble)
	_rocket = RaceKit.node("Rocket", self, Vector3(0, 0.52, 0.05))
	_rocket.rotation.y = 0.0
	for what: String in ["WingLeft", "WingRight"]:
		_wings.append(RaceKit.node(what, self, Vector3(-0.18 if what == "WingLeft" else 0.18, 0.42, 0.05), 1.25))
	_cloud = RaceKit.node("Cloud", self, Vector3(0, 1.75, 0), 0.9)
	_magnet = MeshInstance3D.new()
	_magnet.mesh = SlideTheme.common()["Magnet"]
	_magnet.position = Vector3(0, 0.75, -0.55)
	_magnet.rotation.x = -PI / 2.0
	add_child(_magnet)
	for part: Node3D in [_bubble, _rocket, _cloud, _magnet, _wings[0], _wings[1]]:
		part.hide()
	_flames = _trail(Color.WHITE, 0.11, 34, 0.26, 7.0)
	var hot := Gradient.new()
	hot.set_color(0, Color("#fff3a0"))
	hot.set_color(1, Color("#ff6a1a"))
	hot.add_point(0.35, Color("#ffb52e"))
	_flames.color_ramp = hot
	(_flames.mesh.surface_get_material(0) as StandardMaterial3D).vertex_color_use_as_albedo = true
	var thin := Curve.new()
	thin.add_point(Vector2(0, 1.0))
	thin.add_point(Vector2(1, 0.1))
	_flames.scale_amount_curve = thin
	_spray = _trail(Color("#f4fbff"), 0.075, 40 if racer.human else 16, 0.5, 3.4)
	_spray.top_level = true
	_spray.gravity = Vector3(0, -8, 0)
	_spray.direction = Vector3(0, 0.8, 1)
	_spray.spread = 35.0
	_shadow = MeshInstance3D.new()
	_shadow.mesh = SlideTrack._shadow_mesh(0.75)
	_shadow.top_level = true
	add_child(_shadow)
	pose(0.0)


func _trail(color: Color, size: float, amount: int, time: float, speed: float) -> CPUParticles3D:
	var trail := CPUParticles3D.new()
	trail.mesh = Puff.ball(color, size)
	trail.amount = amount
	trail.lifetime = time
	trail.direction = Vector3(0, 0.1, 1)
	trail.spread = 14.0
	trail.gravity = Vector3.ZERO
	trail.initial_velocity_min = speed * 0.4
	trail.initial_velocity_max = speed
	trail.scale_amount_min = 0.5
	trail.scale_amount_max = 1.4
	trail.position = Vector3(0, 0.35, 0.65)
	trail.local_coords = speed > 5.0
	trail.emitting = false
	trail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(trail)
	return trail


func pose(delta: float) -> void:
	_time += delta
	position = track.place(who.s, who.u, who.h + HEART)
	var sliding := not stand
	penguin.stance = "belly" if sliding else "stand"
	if who.jumps != _jumps:
		_jumps = who.jumps
		var side := -1.0 if randf() < 0.5 else 1.0
		create_tween().tween_method(func(t: float) -> void: _roll = t * TAU * side, 0.0, 1.0, 0.8).set_trans(Tween.TRANS_SINE)
	_spin = _spin + delta * 15.0 if who.slip > 0.0 else lerpf(_spin, roundf(_spin / TAU) * TAU, 1.0 - exp(-14.0 * delta))
	var facing := PI - track.heading(who.s) - (clampf(who.swerve * 0.05, -0.5, 0.5) if sliding else 0.0)
	if shy:
		facing += PI
	_yaw = lerp_angle(_yaw, facing, 1.0 - exp(-9.0 * delta)) if delta > 0.0 else facing
	var tilt := atan(track.slope(who.s))
	if who.flying:
		tilt = clampf(who.climb * 0.05, -0.35, 0.35)
	elif track.ramp_height(who.s, who.u) > 0.05:
		tilt += 0.32
	if who.wings > 0.0:
		tilt = 0.12 + 0.06 * sin(_time * 4.0)
	_tilt = lerpf(_tilt, tilt if sliding else 0.0, 1.0 - exp(-12.0 * delta))
	basis = Basis(Vector3.UP, _yaw + _spin) * Basis(Vector3.RIGHT, -_tilt) * Basis(Vector3.BACK, -_roll + (clampf(who.swerve * 0.055, -0.4, 0.4) if sliding else 0.0))
	if sliding:
		penguin.wings = lerpf(penguin.wings, 0.95 if who.flying or who.strong() else 0.5 + 0.14 * sin(_time * 9.0 + who.index), 1.0 - exp(-8.0 * delta))
	# the penguin looks to +Z of this node, so things for its back are turned round
	_show(_bubble, who.bubble > 0.0 and (who.bubble > 1.6 or fmod(_time, 0.3) < 0.18))
	_bubble.position.y = 0.05
	_show(_rocket, who.rocket > 0.0)
	_rocket.rotation.y = PI
	_show(_magnet, who.magnet > 0.0)
	_magnet.position.z = 0.55
	_magnet.rotation.x = PI / 2.0
	_show(_cloud, who.slow > 0.0)
	_cloud.position.x = 0.12 * sin(_time * 5.0)
	for i in 2:
		_show(_wings[i], who.wings > 0.0)
		_wings[i].rotation = Vector3(0, PI, (0.35 + 0.75 * sin(_time * 11.0)) * (-1.0 if i == 0 else 1.0))
		_wings[i].position.x = 0.18 if i == 0 else -0.18
	_flames.emitting = who.rocket > 0.0 or who.boost > 0.0
	_flames.position = Vector3(0, 0.35 if who.rocket > 0.0 else 0.0, -0.7)
	_flames.direction = Vector3(0, 0.05, -1)
	_spray.emitting = sliding and who.speed > 3.0 and not who.flying and who.wings <= 0.0
	_spray.global_position = track.place(who.s - 0.45, who.u, 0.08)
	_shadow.global_position = track.place(who.s, who.u, track.ramp_height(who.s, who.u) + 0.05)
	_shadow.visible = visible and not stand
	penguin.eyes = "happy" if who.strong() or who.boost > 0.0 or who.flying or stand and who.place <= 3 and who.done() else "open"


## Things pop up instead of just being there.
func _show(what: Node3D, on: bool) -> void:
	if what.visible == on:
		return
	what.visible = on
	if on and what != _bubble:
		var size := what.scale
		what.scale = size * 0.2
		what.create_tween().tween_property(what, "scale", size, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
