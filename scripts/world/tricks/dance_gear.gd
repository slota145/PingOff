class_name DanceGear
extends Node3D
## What a penguin brings along for a victory dance (dances.gd) and never keeps: a frozen fish that is a guitar, or three snowballs.
## Penguin adds it when the dance begins and takes it away when the dance ends or is cut off. It lives next to the model, so it does not matter
## which twin of the penguin is seen. Models: tools/blender/dance_props.py.

const FILE := "res://assets/models/dance/%s.glb"
## They come out of nowhere, and go before the dance ends.
const COMES := 0.10
const GOES := 3.76
const POP := 0.16

## Juggling: a throw on every half of a beat, left and right in turn; the ball lands in the other wing. The last one goes high and lands on the head.
const FIRST := 0.5
const STEP := 0.25
const FLIGHT := 0.60
const LAST := 9
const LAST_FLIGHT := 0.75

var _kind := ""
var _size := 1.0
var _things: Array[Node3D] = []
## Where each ball has left the wing, and for which throw.
var _left: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
var _throw: Array[int] = [-1, -1, -1]


func _init(kind := "", shape := {}) -> void:
	_kind = kind
	if kind == "":
		return
	_size = float(shape["head_z"]) / 1.2
	var body: Vector3 = shape["body"]
	if kind == "guitar":
		_size = lerpf(_size, body.x / 0.43, 0.5)
	for i in 3 if kind == "balls" else 1:
		var thing: Node3D = (load(FILE % ("snowball" if kind == "balls" else "fish_guitar")) as PackedScene).instantiate()
		for mesh: MeshInstance3D in thing.find_children("*", "MeshInstance3D", true, false):
			for k in mesh.mesh.get_surface_count():  # painted points, like all props (furniture_kit.py)
				(mesh.mesh.surface_get_material(k) as StandardMaterial3D).vertex_color_use_as_albedo = true
		thing.scale = Vector3.ONE * 0.001
		add_child(thing)
		_things.append(thing)


## After the pose of the penguin has been set. time = seconds of the dance.
func follow(who: Penguin, time: float) -> void:
	var there := PenguinMove.eased(clampf((time - COMES) / POP, 0.0, 1.0), PenguinMove.BACK) * (1.0 - smoothstep(GOES, GOES + POP * 0.6, time))
	visible = there > 0.01
	if not visible:
		return
	if _kind == "guitar":
		_lean(who, time, there)
	else:
		for i in 3:
			_things[i].transform = Transform3D(Basis(Vector3(0.6, 0.8, 0).normalized(), time * (5.0 + i)).scaled(Vector3.ONE * there * _size * (1.0 - 0.1 * i * (1.0 - there))), _ball(who, i, time))


## The fish on the belly, its neck up to the right of the picture.
func _lean(who: Penguin, time: float, there: float) -> void:
	var shape: Dictionary = Penguin.SHAPES[who.species]
	var body: Vector3 = shape["body"]
	var at := who.on_skin("Body", Vector3(0, body.y * DanceMoves.GUITAR_AT, 1))
	var place := who._body.transform
	var turn := place.basis.orthonormalized() * Basis(Vector3.RIGHT, -0.10) * Basis(Vector3.BACK, 0.40 + 0.03 * sin(time * TAU * 2.0))
	_things[0].transform = Transform3D(turn.scaled(Vector3.ONE * _size * there), place * (at + Vector3(0, 0, 0.015)))


func _ball(who: Penguin, i: int, time: float) -> Vector3:
	var throw := floori((time - FIRST) / STEP)
	throw = mini(throw, LAST)
	throw -= posmod(throw - i, 3)
	if throw < 0:  # not thrown yet; the third one waits on top of the first
		return _on_wing(who, i % 2) + Vector3(0, 0.24 * _size if i == 2 else 0.0, 0)
	var last := throw == LAST
	var part := (time - FIRST - throw * STEP) / (LAST_FLIGHT if last else FLIGHT)
	var goal := _on_head(who) if last else _on_wing(who, (throw + 1) % 2)
	if part >= 1.0:
		return goal
	if _throw[i] != throw:
		_throw[i] = throw
		_left[i] = _on_wing(who, throw % 2)
	return _left[i].lerp(goal, part) + Vector3(0, 4.0 * part * (1.0 - part) * (0.95 if last else 0.72) * _size, 0)


## The tip of a wing: 0 = left, 1 = right.
func _on_wing(who: Penguin, side: int) -> Vector3:
	return who._wing[side].transform * DanceGear.tip(who._wing[side]) + Vector3(0, 0.13 * _size, 0.02)


func _on_head(who: Penguin) -> Vector3:
	return who._head.transform * Vector3(0, who.tall() - who._head_at.y + 0.11 * _size, 0)


## The end of a wing that hangs down, in its own space.
static func tip(wing: Node3D) -> Vector3:
	var mesh := wing as MeshInstance3D
	if mesh == null or mesh.mesh == null:
		return Vector3(0, -0.5, 0)
	var box := mesh.get_aabb()
	return Vector3(box.get_center().x, box.position.y + 0.04, box.get_center().z)
