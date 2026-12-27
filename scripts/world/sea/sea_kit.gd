class_name SeaKit
extends RefCounted
## Models of the open sea: assets/models/sea/<what>.glb, painted with the colours of their points, and what is written about ships.

const FILE := "res://assets/models/sea/%s.glb"

static var _books: Dictionary[String, Dictionary] = {}


static func has(what: String) -> bool:
	return ResourceLoader.exists(FILE % what)


static func model(what: String) -> Node3D:
	if has(what):
		var node: Node3D = (load(FILE % what) as PackedScene).instantiate()
		KartWorld.painted(node)
		return node
	push_warning("No sea model " + what)
	var spare := Node3D.new()
	var part := MeshInstance3D.new()
	part.mesh = SlideTheme.common()["Heart"]
	spare.add_child(part)
	return spare


## The same without shadows.
static func light(what: String) -> Node3D:
	var node := model(what)
	for part: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false) + ([node] if node is GeometryInstance3D else []):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


## book: ships, rivals, creatures or islands.
static func written(book: String, what: String) -> Dictionary:
	if not _books.has(book):
		var file := "res://assets/models/sea/%s.json" % book
		_books[book] = JSON.parse_string(FileAccess.get_file_as_string(file)) if FileAccess.file_exists(file) else {}
	return _books[book].get(what, {})
