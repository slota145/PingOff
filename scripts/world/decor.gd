class_name Decor
extends Node3D
## Decorations of the bay from eggs. TODO (helper): models, places, what they do when tapped.

var enclosure: Enclosure


func _ready() -> void:
	refresh()


## Puts out everything the player has, also after the bay has grown.
func refresh() -> void:
	pass


## The decoration under the finger, or "".
func at_point(_camera: Camera3D, _point: Vector2) -> String:
	return ""


## Tapped: it does something nice.
func play(_id: String) -> void:
	pass


## Fresh from an egg: comes to its place in a nice way (the camera is already looking there).
func arrive(_id: String) -> void:
	refresh()


## Where it stands.
func place_of(_id: String) -> Vector3:
	return Vector3.ZERO
