class_name RaceKit
extends RefCounted
## Models of the belly race (assets/models/slide/race.glb, tools/blender/race.py), one mesh each.

const FILE := "res://assets/models/slide/race.glb"

static var _all: Dictionary[String, Mesh] = {}


static func mesh(what: String) -> Mesh:
	if _all.is_empty() and ResourceLoader.exists(FILE):
		_all = SlideTheme._meshes(FILE)
	if _all.has(what):
		return _all[what]
	push_warning("No race model " + what)
	return SlideTheme.common()["Heart"]


static func node(what: String, parent: Node, at := Vector3.ZERO, size := 1.0) -> MeshInstance3D:
	var one := MeshInstance3D.new()
	one.mesh = mesh(what)
	one.position = at
	one.scale = Vector3.ONE * size
	parent.add_child(one)
	return one
