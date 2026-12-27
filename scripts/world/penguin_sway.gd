class_name PenguinSway
extends RefCounted
## A dangling part of a penguin (nodes called Sway...): swings around its origin like a damped spring when the penguin moves
## or turns. Hanging things are pulled down, things standing up (a pompom, an antenna) only bend. Stable at any frame rate.

const STIFFNESS := 90.0
const DAMPING := 7.0
## How strongly the movement throws it about.
const FLING := 0.055
const DRAG := 0.10

var node: Node3D
## Pitch and roll of the swing.
var angle := Vector2.ZERO

var _rest: Transform3D
var _speed := Vector2.ZERO
var _up := false
## Which way is away from the body (flat, in the space of the parent).
var _out := Vector2.ZERO
## Swing limits: into the body, away from it, sideways.
var _into := 0.45
var _away := 0.45
var _side := 0.45
## How far its own weight may pull it away from the body.
var _droop := 0.22
## A plait of a beard: so long. It slides over the chest when the head is bowed, and lies on the ground before a penguin on its belly.
var _plait := 0.0
var _last := Vector3.INF
var _velocity := Vector3.ZERO
var _push := Vector3.ZERO
var _yaw := 0.0


func _init(what: Node3D) -> void:
	node = what
	_rest = what.transform
	var box := AABB(Vector3.DOWN * 0.1, Vector3.ZERO)
	var first := true
	var meshes := what.find_children("*", "MeshInstance3D", true, false)
	if what is MeshInstance3D:
		meshes.append(what)
	for mesh: MeshInstance3D in meshes:
		var own := mesh.get_aabb() if mesh == what else mesh.transform * mesh.get_aabb()
		box = own if first else box.merge(own)
		first = false
	_up = (_rest.basis * box.get_center()).y > 0.0
	if not _up:
		var middle := _rest * box.get_center()
		_out = Vector2(middle.x, middle.z).normalized()
		_into = 0.05
		_droop = 0.15 if what.name.begins_with("SwayCape") else 0.22
		_away = 1.15 if what.name.begins_with("SwayCape") else 0.95
		_side = 0.30 if what.name.begins_with("SwayCape") else 0.55
		if what.name.begins_with("SwayPlait"):
			_plait = -box.position.y
			_away = 1.35


## Goes on swinging like another one in the same place (penguin_rig.gd).
func take_over(other: PenguinSway) -> void:
	angle = other.angle
	_speed = other._speed
	_last = other._last
	_velocity = other._velocity
	_push = other._push
	_yaw = other._yaw


## After the pose of the penguin has been set. top = the penguin itself.
func move(delta: float, top: Node3D) -> void:
	if delta <= 0.0:
		return
	var space := (node.get_parent() as Node3D).global_transform
	var at := space * _rest.origin
	var yaw := top.global_rotation.y
	if _last == Vector3.INF or _last.distance_to(at) > 1.5:  # just created or moved to another place
		_last = at
		_yaw = yaw
		_velocity = Vector3.ZERO
	var velocity := ((at - _last) / delta).limit_length(12.0)
	var turning := clampf(angle_difference(_yaw, yaw) / delta, -14.0, 14.0)
	_last = at
	_yaw = yaw
	var push := ((_velocity - velocity) / maxf(delta, 0.016)).limit_length(30.0) * FLING - velocity * DRAG
	_velocity = velocity
	_push = _push.lerp(push, 1.0 - exp(-22.0 * delta))
	var turn := space.basis.orthonormalized().inverse()
	var pull := turn * _push
	if not _up:
		# on the belly or in a roll: it lies on the back and the wind along the body keeps it flat
		var upright := clampf(space.basis.orthonormalized().y.y, 0.0, 1.0)
		turning *= upright
		pull *= lerpf(0.25, 1.0, upright) / (1.0 + 2.0 * maxf(0.0, -pull.y))
	var goal := Vector2.ZERO
	if _up:
		goal = Vector2(pull.z, -pull.x) * 0.8
	else:
		# lying down it does not hang through the ground
		var hang := turn * Vector3.DOWN
		goal = _limit(Vector2(atan2(-hang.z, maxf(-hang.y, 0.2)), atan2(hang.x, maxf(-hang.y, 0.2))), _droop)
		if _plait > 0.0:
			goal = _limit(Vector2(atan2(-hang.z, maxf(-hang.y, 0.2)), 0.0) * 1.7, 1.0)
			var size := top.global_basis.y.length()
			var room := (at.y - top.global_position.y) / size - 0.05
			if room < _plait:
				goal = Vector2(-_out.y, _out.x) * acos(clampf(room / _plait, 0.0, 1.0))
		goal += Vector2(-pull.z, pull.x)
	step(goal + spread(turning), delta)
	node.transform = Transform3D(Basis.from_euler(Vector3(angle.x, 0, angle.y)) * _rest.basis, _rest.origin)


## Turning quickly spreads a cape or a scarf outwards.
func spread(turning: float) -> Vector2:
	var out := minf(turning * turning * 0.012, 0.9)
	return Vector2(-_out.y, _out.x) * out


## One step of the spring towards the goal, solved backwards in time so that a long frame cannot blow it up.
func step(goal: Vector2, delta: float) -> void:
	goal = _limit(goal)
	_speed = (_speed + (goal - angle) * STIFFNESS * delta) / (1.0 + DAMPING * delta + STIFFNESS * delta * delta)
	angle += _speed * delta
	var kept := _limit(angle)
	if not kept.is_equal_approx(angle):
		_speed *= -0.25  # soft stop at the body
		angle = kept


func _limit(what: Vector2, away := _away) -> Vector2:
	if _up:
		return what.limit_length(away)
	# along: away from the body or into it; across: to the side
	var axis := Vector2(-_out.y, _out.x)
	var across := Vector2(-axis.y, axis.x)
	return axis * clampf(what.dot(axis), -_into, away) + across * clampf(what.dot(across), -_side, _side)
